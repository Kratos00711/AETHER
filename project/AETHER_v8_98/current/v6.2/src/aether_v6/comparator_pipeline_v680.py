"""Canonical callback-based comparator pipeline execution (v6.80).

This module composes real caller-supplied phase functions into one complete,
sequential pipeline record. Method algorithms remain in their existing modules;
this layer owns orchestration, timing boundaries, post-call counter extraction,
and fail-closed assembly. It does not infer unreported counters or memory/GPU
usage and it does not create experiment seeds.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Sequence
import time

from .baseline_instrumentation_v668 import ExecutionContext
from .bmps_resource_accounting_v664 import COUNT_FIELDS, PHASE_TIME_FIELDS, ResourceRecord
from .pipeline_assembly_v678 import PHASE_TO_FIELD, PipelinePhase, AssembledPipeline, assemble_pipeline_record


@dataclass(frozen=True)
class PhaseMeasurement:
    """Metrics extracted from a completed phase's actual return value."""
    counts: Mapping[str, int] = field(default_factory=dict)
    test_episodes: int | None = None
    native_work_unit: str | None = None
    native_work_count: int | None = None
    notes: str = ""

    def validate(self) -> "PhaseMeasurement":
        if not isinstance(self.counts, Mapping):
            raise ValueError("PhaseMeasurement.counts must be a mapping")
        unknown = set(self.counts) - set(COUNT_FIELDS)
        forbidden = {"test_episodes", "native_work_count"} & set(self.counts)
        if unknown or forbidden:
            raise ValueError(f"invalid phase count fields: {sorted(unknown | forbidden)}")
        for name, value in self.counts.items():
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{name} must be a non-negative integer")
        if self.test_episodes is not None and (
            isinstance(self.test_episodes, bool) or not isinstance(self.test_episodes, int)
            or self.test_episodes < 1
        ):
            raise ValueError("test_episodes must be a positive integer or None")
        if (self.native_work_unit is None) != (self.native_work_count is None):
            raise ValueError("native_work_unit and native_work_count must be supplied together")
        if self.native_work_unit is not None and (
            not isinstance(self.native_work_unit, str) or not self.native_work_unit.strip()
        ):
            raise ValueError("native_work_unit must be a non-empty string")
        if self.native_work_count is not None and (
            isinstance(self.native_work_count, bool) or not isinstance(self.native_work_count, int)
            or self.native_work_count < 0
        ):
            raise ValueError("native_work_count must be a non-negative integer")
        if not isinstance(self.notes, str):
            raise ValueError("notes must be a string")
        return self


@dataclass(frozen=True)
class PhaseCall:
    """One ordered phase callback, optional metrics extractor and run predicate."""
    name: str
    call: Callable[[], Any]
    measure: Callable[[Any], PhaseMeasurement] = lambda _result: PhaseMeasurement()
    when: Callable[[], bool] | None = None

    def validate(self) -> "PhaseCall":
        if self.name not in PHASE_TO_FIELD:
            raise ValueError(f"unsupported pipeline phase: {self.name}")
        if not callable(self.call) or not callable(self.measure):
            raise ValueError("phase call and measure must be callable")
        if self.when is not None and not callable(self.when):
            raise ValueError("phase when predicate must be callable or None")
        return self


@dataclass(frozen=True)
class PipelinePlan:
    """Declared phase coverage and aggregation policy for one comparator family."""
    required_phases: tuple[str, ...]
    additive_count_fields: tuple[str, ...] = ()
    required_resource_fields: tuple[str, ...] = (
        "test_episodes", "end_to_end_wall_seconds", "native_work_unit", "native_work_count",
    )
    single_phase_count_fields: tuple[str, ...] = ("test_episodes",)

    def validate(self) -> "PipelinePlan":
        if not self.required_phases or any(p not in PHASE_TO_FIELD for p in self.required_phases):
            raise ValueError("plan must declare at least one supported required phase")
        if len(set(self.required_phases)) != len(self.required_phases):
            raise ValueError("required phases cannot contain duplicates")
        unknown_additive = set(self.additive_count_fields) - set(COUNT_FIELDS)
        unknown_single = set(self.single_phase_count_fields) - set(COUNT_FIELDS)
        if unknown_additive or unknown_single:
            raise ValueError(f"unknown count fields in plan: {sorted(unknown_additive | unknown_single)}")
        if set(self.additive_count_fields) & set(self.single_phase_count_fields):
            raise ValueError("count fields cannot be both additive and single-phase")
        return self


def run_comparator_pipeline(
    *,
    method_id: str,
    context: ExecutionContext,
    phases: Sequence[PhaseCall],
    plan: PipelinePlan,
    evaluation_contract: Mapping[str, object] | None = None,
    execution_stage: str = "development",
) -> tuple[tuple[Any, ...], AssembledPipeline]:
    """Execute and assemble one real comparator pipeline.

    Each phase's `call` is timed independently. Its `measure` callback runs
    immediately after the call and extracts native counters from the returned
    object. Extraction time is part of the end-to-end wall duration but is not
    mislabeled as algorithm phase time. Exceptions propagate; no successful
    assembled record is returned for a partial/failed pipeline.

    In-process CPU is measured with `time.process_time` and is therefore
    process CPU, not direct-child or process-tree CPU. RSS/GPU fields remain
    missing unless a different, explicitly measured harness is used.
    """
    context.validate()
    plan.validate()
    from .evaluation_entrypoint_guard_v721 import preflight_entrypoint
    preflight_entrypoint(
        evaluation_contract=evaluation_contract,
        evaluation_method_id=method_id if evaluation_contract is not None else None,
        execution_stage=execution_stage,
    )
    if not isinstance(method_id, str) or not method_id.strip():
        raise ValueError("method_id must be a non-empty string")
    if not phases:
        raise ValueError("at least one phase callback is required")
    validated = tuple(p.validate() for p in phases)
    outputs: list[Any] = []
    phase_records: list[PipelinePhase] = []
    pipeline_start = time.perf_counter()

    for spec in validated:
        # Conditional phases are omitted entirely, not recorded as zero-time
        # placeholders. This preserves early-stop semantics and phase meaning.
        if spec.when is not None and not spec.when():
            continue
        start = time.perf_counter()
        cpu_start = time.process_time()
        result = spec.call()
        cpu_seconds = time.process_time() - cpu_start
        end = time.perf_counter()
        metrics = spec.measure(result)
        if not isinstance(metrics, PhaseMeasurement):
            raise ValueError(f"phase {spec.name} measure callback must return PhaseMeasurement")
        metrics.validate()

        phase_values = {field_name: None for field_name in PHASE_TIME_FIELDS}
        phase_values[PHASE_TO_FIELD[spec.name]] = end - start
        record = ResourceRecord(
            method_id=method_id,
            condition_id=context.condition_id,
            budget_mode=context.budget_mode,
            test_seed_block=context.test_seed_block,
            test_seed_manifest_sha256=context.test_seed_manifest_sha256,
            evaluation_world_manifest_sha256=context.evaluation_world_manifest_sha256,
            hardware_fingerprint=context.hardware_fingerprint,
            software_fingerprint=context.software_fingerprint,
            algorithm_seed=context.algorithm_seed,
            wallclock_measurement_method=context.wallclock_measurement_method,
            test_episodes=metrics.test_episodes,
            native_work_unit=metrics.native_work_unit,
            native_work_count=metrics.native_work_count,
            cpu_seconds=cpu_seconds,
            end_to_end_wall_seconds=end - start,
            notes=metrics.notes,
            **phase_values,
            **dict(metrics.counts),
        ).validate()
        phase_records.append(PipelinePhase(
            spec.name, record, start - pipeline_start, end - pipeline_start,
        ))
        outputs.append(result)

    pipeline_wall = time.perf_counter() - pipeline_start
    # Preserve every explicitly measured count that occurs in one phase. A
    # repeated count is summed only if the plan explicitly declares it additive.
    count_occurrences: dict[str, int] = {name: 0 for name in COUNT_FIELDS}
    for phase in phase_records:
        for name in COUNT_FIELDS:
            if getattr(phase.record, name) is not None:
                count_occurrences[name] += 1
    if count_occurrences["test_episodes"] > 1:
        raise ValueError("single-phase count test_episodes must be measured in exactly one phase")
    repeated_non_additive = {
        name for name, occurrences in count_occurrences.items()
        if occurrences > 1 and name not in plan.additive_count_fields
    }
    if repeated_non_additive:
        raise ValueError(
            "count fields observed in multiple phases require an explicit additive policy: "
            f"{sorted(repeated_non_additive)}"
        )
    inferred_single = {
        name for name, occurrences in count_occurrences.items()
        if occurrences == 1 and name not in plan.additive_count_fields
    }
    declared_single_observed = {
        name for name in plan.single_phase_count_fields if count_occurrences[name] == 1
    }
    single_fields = tuple(sorted(declared_single_observed | inferred_single))
    if set(single_fields) & set(plan.additive_count_fields):
        raise ValueError("a count field observed once cannot also be declared additive")

    assembled = assemble_pipeline_record(
        phase_records,
        pipeline_wall_seconds=pipeline_wall,
        required_phases=plan.required_phases,
        additive_count_fields=plan.additive_count_fields,
        single_phase_count_fields=single_fields,
        required_resource_fields=plan.required_resource_fields,
    )
    if evaluation_contract is not None:
        from .comparator_panel_audit_v727 import audit_contract_record
        audit_contract_record(evaluation_contract, assembled.record)
    return tuple(outputs), assembled
