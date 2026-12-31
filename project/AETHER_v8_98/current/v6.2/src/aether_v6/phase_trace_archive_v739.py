"""Portable, fail-closed archive/replay validation for phase-event traces (v7.39)."""
from __future__ import annotations
from dataclasses import asdict
import hashlib, json
from typing import Iterable
from .pipeline_assembly_v678 import PhaseEvent, phase_event_trace_digest

SCHEMA = "aether.phase-event-trace.v1"


def export_phase_trace(events: Iterable[PhaseEvent], *, run_id: str, method_id: str,
                       pipeline_id: str, source_record_sha256: str | None = None) -> dict:
    items = tuple(e.validate() for e in events)
    if not items:
        raise ValueError("phase trace must contain at least one event")
    for name, value in (("run_id", run_id), ("method_id", method_id), ("pipeline_id", pipeline_id)):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} must be a non-empty string")
    if source_record_sha256 is not None and (not isinstance(source_record_sha256, str) or len(source_record_sha256) != 64 or any(c not in '0123456789abcdef' for c in source_record_sha256)):
        raise ValueError("source_record_sha256 must be lowercase SHA-256 or None")
    payload = {"schema": SCHEMA, "run_id": run_id, "method_id": method_id,
               "pipeline_id": pipeline_id, "source_record_sha256": source_record_sha256,
               "events": [asdict(e) for e in items], "event_count": len(items),
               "trace_sha256": phase_event_trace_digest(items)}
    validate_phase_trace_archive(payload)
    return payload


def validate_phase_trace_archive(archive: dict, *, expected_run_id: str | None = None,
                                 expected_method_id: str | None = None) -> tuple[PhaseEvent, ...]:
    if not isinstance(archive, dict) or archive.get("schema") != SCHEMA:
        raise ValueError("unsupported phase trace schema")
    for key in ("run_id", "method_id", "pipeline_id"):
        if not isinstance(archive.get(key), str) or not archive[key].strip():
            raise ValueError(f"archive {key} missing")
    if expected_run_id is not None and archive["run_id"] != expected_run_id:
        raise ValueError("run identity mismatch")
    if expected_method_id is not None and archive["method_id"] != expected_method_id:
        raise ValueError("method identity mismatch")
    raw = archive.get("events")
    if not isinstance(raw, list) or not raw:
        raise ValueError("archive events must be a non-empty list")
    events = tuple(PhaseEvent(**item).validate() for item in raw)
    if archive.get("event_count") != len(events):
        raise ValueError("event_count mismatch")
    if [e.invocation_index for e in events] != list(range(len(events))):
        raise ValueError("invocation indices must be contiguous and ordered")
    pid = events[0].process_id
    clock = events[0].monotonic_clock
    previous_end = -1.0
    for event in events:
        if event.process_id != pid or event.monotonic_clock != clock:
            raise ValueError("phase trace crosses process or clock identity")
        if event.start_offset_seconds < previous_end:
            raise ValueError("phase events overlap or are out of order")
        previous_end = event.end_offset_seconds
    digest = phase_event_trace_digest(events)
    if archive.get("trace_sha256") != digest:
        raise ValueError("phase trace digest mismatch")
    source_digest = archive.get("source_record_sha256")
    if source_digest is not None and (not isinstance(source_digest, str) or len(source_digest) != 64 or any(c not in '0123456789abcdef' for c in source_digest)):
        raise ValueError("invalid source record digest")
    return events


def canonical_archive_bytes(archive: dict) -> bytes:
    validate_phase_trace_archive(archive)
    return json.dumps(archive, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def archive_sha256(archive: dict) -> str:
    return hashlib.sha256(canonical_archive_bytes(archive)).hexdigest()


def validate_aggregation_identity(archives: Iterable[dict]) -> tuple[str, str, str]:
    """Require every trace merged into one aggregate to share run/method/pipeline identity."""
    items=tuple(archives)
    if not items: raise ValueError("at least one trace archive is required")
    for item in items: validate_phase_trace_archive(item)
    identity=tuple(items[0][k] for k in ("run_id","method_id","pipeline_id"))
    for item in items[1:]:
        other=tuple(item[k] for k in ("run_id","method_id","pipeline_id"))
        if other!=identity: raise ValueError("aggregation boundary identity mismatch")
    return identity
