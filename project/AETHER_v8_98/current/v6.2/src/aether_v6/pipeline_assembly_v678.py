"""Fail-closed assembly of complete comparator resource pipelines (v6.78).

This layer does not execute algorithms. The caller must wrap each real phase,
record its monotonic start/end offsets relative to one pipeline clock, and
measure the whole pipeline independently. Sequential execution is required:
concurrent phase intervals are rejected rather than double-counted or guessed.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict, replace
import hashlib
import json
import os
from typing import Callable, Mapping, Sequence, Any
import math
import time

from .bmps_resource_accounting_v664 import (
    COUNT_FIELDS, PHASE_TIME_FIELDS, RESOURCE_FIELDS, ResourceRecord, aggregate_phase_records,
)

PHASE_TO_FIELD = {
    "setup": "setup_seconds", "training": "training_seconds",
    "tuning": "tuning_seconds", "inference": "inference_seconds",
    "environment": "environment_seconds", "scoring": "scoring_seconds",
    "validation": "validation_seconds", "test": "test_seconds",
    "logging": "logging_seconds",
}


@dataclass(frozen=True)
class PipelinePhase:
    """One measured phase record and its interval on the pipeline clock."""
    name: str
    record: ResourceRecord
    start_seconds: float
    end_seconds: float

    def validate(self) -> "PipelinePhase":
        if self.name not in PHASE_TO_FIELD:
            raise ValueError(f"unsupported pipeline phase: {self.name}")
        for key, value in (("start_seconds", self.start_seconds), ("end_seconds", self.end_seconds)):
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError(f"{key} must be finite")
        if self.start_seconds < 0 or self.end_seconds <= self.start_seconds:
            raise ValueError("phase interval must have 0 <= start < end")
        rec = self.record.validate()
        populated = [field for field in PHASE_TIME_FIELDS if getattr(rec, field) is not None]
        expected = PHASE_TO_FIELD[self.name]
        if populated != [expected]:
            raise ValueError(f"phase {self.name} must populate only {expected}; found {populated}")
        observed = float(getattr(rec, expected))
        interval = float(self.end_seconds - self.start_seconds)
        tolerance = max(1e-4, 0.02 * max(observed, interval))
        if abs(observed - interval) > tolerance:
            raise ValueError(
                f"phase {self.name} interval ({interval:.6f}s) disagrees with recorded duration "
                f"({observed:.6f}s) beyond tolerance ({tolerance:.6f}s)"
            )
        return self


@dataclass(frozen=True)
class PhaseEvent:
    """Auditable event for one attempted phase invocation."""
    invocation_index: int
    phase_name: str
    start_offset_seconds: float
    end_offset_seconds: float
    duration_seconds: float
    status: str
    monotonic_clock: str
    monotonic_resolution_seconds: float
    process_cpu_seconds: float | None
    process_id: int
    exception_type: str | None = None
    measurement_scope: str = "current_process_only"

    def validate(self):
        import math
        if isinstance(self.invocation_index, bool) or not isinstance(self.invocation_index, int) or self.invocation_index < 0:
            raise ValueError("phase event invocation_index must be a non-negative integer")
        if self.phase_name not in PHASE_TO_FIELD:
            raise ValueError("phase event phase_name is unsupported")
        if self.status not in {"completed", "failed"}:
            raise ValueError("phase event status must be completed or failed")
        for name, value in (("start_offset_seconds",self.start_offset_seconds),
                            ("end_offset_seconds",self.end_offset_seconds),
                            ("duration_seconds",self.duration_seconds),
                            ("monotonic_resolution_seconds",self.monotonic_resolution_seconds)):
            if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
                raise ValueError(f"phase event {name} must be finite")
        if self.start_offset_seconds < 0 or self.end_offset_seconds <= self.start_offset_seconds:
            raise ValueError("phase event interval must have 0 <= start < end")
        if self.duration_seconds <= 0 or self.monotonic_resolution_seconds <= 0:
            raise ValueError("phase event duration and clock resolution must be positive")
        if abs((self.end_offset_seconds-self.start_offset_seconds)-self.duration_seconds) > max(1e-6, self.duration_seconds*1e-6):
            raise ValueError("phase event duration does not match interval")
        if self.monotonic_clock != "perf_counter":
            raise ValueError("phase event monotonic_clock must be perf_counter")
        if isinstance(self.process_id,bool) or not isinstance(self.process_id,int) or self.process_id <= 0:
            raise ValueError("phase event process_id must be positive")
        if self.process_cpu_seconds is not None and (isinstance(self.process_cpu_seconds,bool) or
                not isinstance(self.process_cpu_seconds,(int,float)) or not math.isfinite(self.process_cpu_seconds) or self.process_cpu_seconds < 0):
            raise ValueError("phase event process_cpu_seconds must be finite and non-negative or None")
        if self.status == "failed" and (not isinstance(self.exception_type,str) or not self.exception_type.strip()):
            raise ValueError("failed phase event requires exception_type")
        if self.status == "completed" and self.exception_type is not None:
            raise ValueError("completed phase event cannot have exception_type")
        if not isinstance(self.measurement_scope,str) or not self.measurement_scope.strip():
            raise ValueError("phase event measurement_scope must be non-empty")
        return self


def phase_event_trace_digest(events):
    """Stable digest over the ordered event trace (excluding no fields)."""
    payload=[asdict(event.validate()) for event in events]
    raw=json.dumps(payload,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


@dataclass(frozen=True)
class AssembledPipeline:
    record: ResourceRecord
    phases: tuple[PipelinePhase, ...]
    required_phases: tuple[str, ...]
    unallocated_wall_seconds: float
    phase_events: tuple[PhaseEvent, ...] = ()
    phase_event_trace_sha256: str | None = None


def assemble_pipeline_record(
    phases: Sequence[PipelinePhase],
    *,
    pipeline_wall_seconds: float,
    required_phases: Sequence[str],
    additive_count_fields: Sequence[str] = (),
    single_phase_count_fields: Sequence[str] = ("test_episodes",),
    required_resource_fields: Sequence[str] = (
        "test_episodes", "end_to_end_wall_seconds", "native_work_unit", "native_work_count",
    ),
) -> AssembledPipeline:
    """Assemble one complete, sequential comparator pipeline or reject it.

    `pipeline_wall_seconds` must be independently measured around the entire
    orchestration. `start_seconds`/`end_seconds` are offsets from that same
    monotonic clock. Missing required phases, overlaps, provenance gaps,
    duplicate required phase omission, mismatched phase identity, and missing
    required output fields all fail closed.

    Repeated phase names are permitted (e.g. multiple validation batches), but
    every required phase must occur at least once. Concurrent execution is not
    supported by this contract; parallel pipelines need a separate accounting
    model with explicit concurrency/resource attribution.
    """
    if not phases:
        raise ValueError("at least one pipeline phase is required")
    if isinstance(pipeline_wall_seconds, bool) or not isinstance(pipeline_wall_seconds, (int, float)) or not math.isfinite(pipeline_wall_seconds) or pipeline_wall_seconds <= 0:
        raise ValueError("pipeline_wall_seconds must be finite and positive")
    if not required_phases or any(p not in PHASE_TO_FIELD for p in required_phases):
        raise ValueError("required_phases must contain supported phase names")
    if len(set(required_phases)) != len(tuple(required_phases)):
        raise ValueError("required_phases cannot contain duplicates")
    validated = tuple(p.validate() for p in phases)
    missing = sorted(set(required_phases) - {p.name for p in validated})
    if missing:
        raise ValueError(f"pipeline is missing required phases: {missing}")

    ordered = tuple(sorted(validated, key=lambda p: (p.start_seconds, p.end_seconds, p.name)))
    previous_end = 0.0
    for index, phase in enumerate(ordered):
        if phase.end_seconds > float(pipeline_wall_seconds) + 1e-6:
            raise ValueError(f"phase {phase.name} extends beyond pipeline wall interval")
        if index and phase.start_seconds < previous_end - 1e-6:
            raise ValueError(
                f"overlapping/concurrent phases are unsupported: previous end={previous_end:.6f}, "
                f"{phase.name} start={phase.start_seconds:.6f}"
            )
        previous_end = phase.end_seconds

    # ResourceRecord's hashes are optional for isolated phase records; they
    # become mandatory at the complete-pipeline boundary.
    first = ordered[0].record
    for field in ("test_seed_manifest_sha256", "evaluation_world_manifest_sha256", "algorithm_seed"):
        if getattr(first, field) is None:
            raise ValueError(f"complete pipeline requires provenance field {field}")
    for phase in ordered:
        for field in ("test_seed_manifest_sha256", "evaluation_world_manifest_sha256", "algorithm_seed"):
            if getattr(phase.record, field) != getattr(first, field):
                raise ValueError(f"phase records disagree on {field}")

    record = aggregate_phase_records(
        [p.record for p in ordered],
        pipeline_wall_seconds=float(pipeline_wall_seconds),
        additive_count_fields=additive_count_fields,
        single_phase_count_fields=single_phase_count_fields,
    )
    missing_fields = [field for field in required_resource_fields if
                      field not in RESOURCE_FIELDS and field not in {"native_work_unit"}]
    if missing_fields:
        raise ValueError(f"unknown required resource fields: {sorted(missing_fields)}")
    absent = [field for field in required_resource_fields if getattr(record, field, None) is None]
    if absent:
        raise ValueError(f"assembled pipeline is missing required resource measurements: {sorted(absent)}")

    # The aggregate record stores one total per phase *type*. Repeated
    # interleaved phases (e.g. inference/environment per decision) must not
    # multiply that aggregate total by their occurrence count.
    phase_total = sum(
        float(getattr(record, field_name))
        for field_name in {PHASE_TO_FIELD[p.name] for p in ordered}
    )
    unallocated = float(pipeline_wall_seconds) - phase_total
    if unallocated < -max(1e-6, 1e-6 * float(pipeline_wall_seconds)):
        raise ValueError("phase durations exceed independently measured pipeline wall time")
    clock = time.get_clock_info("perf_counter")
    events = tuple(PhaseEvent(
        invocation_index=index, phase_name=phase.name,
        start_offset_seconds=float(phase.start_seconds), end_offset_seconds=float(phase.end_seconds),
        duration_seconds=float(phase.end_seconds-phase.start_seconds), status="completed",
        monotonic_clock="perf_counter", monotonic_resolution_seconds=float(clock.resolution),
        process_cpu_seconds=(float(phase.record.cpu_seconds) if phase.record.cpu_seconds is not None else None),
        process_id=os.getpid(),
    ).validate() for index, phase in enumerate(ordered))
    trace_json = json.dumps([asdict(event) for event in events], sort_keys=True, separators=(",", ":"), allow_nan=False)
    trace_digest = hashlib.sha256(trace_json.encode()).hexdigest()
    record = replace(record, phase_event_trace_json=trace_json,
                     phase_event_trace_sha256=trace_digest).validate()
    return AssembledPipeline(
        record=record, phases=ordered, required_phases=tuple(required_phases),
        unallocated_wall_seconds=max(0.0, unallocated), phase_events=events,
        phase_event_trace_sha256=phase_event_trace_digest(events),
    )


class PipelineRecorder:
    """Sequential per-method recorder for real comparator orchestration.

    Start it before setup; call ``run_phase`` around every phase; then call
    ``finish`` with the independently observed whole-pipeline wall duration
    (normally captured immediately before finish). The recorder does not
    launch experiments or infer counters. Callers must supply method-native
    counters returned by the implementation.
    """

    def __init__(self, *, method_id: str, context):
        if not isinstance(method_id, str) or not method_id.strip():
            raise ValueError("method_id must be a non-empty string")
        self.method_id = method_id
        self.context = context.validate()
        self._pipeline_start = time.perf_counter()
        self._phases: list[PipelinePhase] = []
        self._events: list[PhaseEvent] = []
        self._finished = False

    @property
    def phase_events(self) -> tuple[PhaseEvent, ...]:
        return tuple(self._events)

    @property
    def phase_event_trace_sha256(self) -> str:
        return phase_event_trace_digest(self._events)

    def run_phase(
        self, name: str, call: Callable[[], Any], *,
        counts: Mapping[str, int] | None = None,
        test_episodes: int | None = None,
        native_work_unit: str | None = None,
        native_work_count: int | None = None,
        notes: str = "",
    ) -> Any:
        if self._finished:
            raise RuntimeError("pipeline recorder is already finished")
        if name not in PHASE_TO_FIELD:
            raise ValueError(f"unsupported pipeline phase: {name}")
        if not callable(call):
            raise ValueError("call must be callable")
        if (native_work_unit is None) != (native_work_count is None):
            raise ValueError("native_work_unit and native_work_count must be supplied together")
        unknown = set()
        if test_episodes is not None and (isinstance(test_episodes, bool) or not isinstance(test_episodes, int) or test_episodes < 1):
            raise ValueError("test_episodes must be a positive integer or None")

        invocation_index = len(self._events)
        start = time.perf_counter()
        cpu_start = time.process_time()
        try:
            result = call()
            count_values = dict(counts() if callable(counts) else (counts or {}))
        except BaseException as exc:
            end = time.perf_counter()
            cpu_elapsed = time.process_time() - cpu_start
            clock = time.get_clock_info("perf_counter")
            self._events.append(PhaseEvent(
                invocation_index, name, start-self._pipeline_start, end-self._pipeline_start,
                end-start, "failed", "perf_counter", float(clock.resolution), cpu_elapsed,
                os.getpid(), type(exc).__name__,
            ).validate())
            raise
        unknown = set(count_values) - set(COUNT_FIELDS)
        forbidden_counts = {"native_work_count", "test_episodes"} & set(count_values)
        if unknown or forbidden_counts:
            raise ValueError(f"invalid counts mapping fields: {sorted(unknown | forbidden_counts)}")
        for key, value in count_values.items():
            if value is not None and (isinstance(value, bool) or not isinstance(value, int) or value < 0):
                raise ValueError(f"{key} must be a non-negative integer or None")
        cpu_seconds = time.process_time() - cpu_start
        end = time.perf_counter()
        elapsed = end - start
        clock = time.get_clock_info("perf_counter")
        self._events.append(PhaseEvent(
            invocation_index, name, start-self._pipeline_start, end-self._pipeline_start,
            elapsed, "completed", "perf_counter", float(clock.resolution), cpu_seconds,
            os.getpid(),
        ).validate())
        values = {field: None for field in PHASE_TIME_FIELDS}
        values[PHASE_TO_FIELD[name]] = elapsed
        record = ResourceRecord(
            method_id=self.method_id, condition_id=self.context.condition_id,
            budget_mode=self.context.budget_mode, test_seed_block=self.context.test_seed_block,
            test_seed_manifest_sha256=self.context.test_seed_manifest_sha256,
            evaluation_world_manifest_sha256=self.context.evaluation_world_manifest_sha256,
            hardware_fingerprint=self.context.hardware_fingerprint,
            software_fingerprint=self.context.software_fingerprint,
            algorithm_seed=self.context.algorithm_seed,
            wallclock_measurement_method=self.context.wallclock_measurement_method,
            test_episodes=test_episodes,
            native_work_unit=(native_work_unit() if callable(native_work_unit) else native_work_unit),
            native_work_count=(native_work_count() if callable(native_work_count) else native_work_count),
            end_to_end_wall_seconds=elapsed, cpu_seconds=cpu_seconds,
            notes=notes, **values, **count_values,
        ).validate()
        self._phases.append(PipelinePhase(name, record, start - self._pipeline_start, end - self._pipeline_start))
        return result

    def finish(
        self, *, required_phases: Sequence[str],
        additive_count_fields: Sequence[str] = (),
        single_phase_count_fields: Sequence[str] = ("test_episodes",),
        required_resource_fields: Sequence[str] = (
            "test_episodes", "end_to_end_wall_seconds", "native_work_unit", "native_work_count",
        ),
    ) -> AssembledPipeline:
        if self._finished:
            raise RuntimeError("pipeline recorder can only be finished once")
        self._finished = True
        pipeline_wall = time.perf_counter() - self._pipeline_start
        return assemble_pipeline_record(
            self._phases, pipeline_wall_seconds=pipeline_wall,
            required_phases=required_phases, additive_count_fields=additive_count_fields,
            single_phase_count_fields=single_phase_count_fields,
            required_resource_fields=required_resource_fields,
        )
