"""Deterministic artifact comparison for repeated AETHER runs (v7.26).

This utility compares two already-produced run artifacts. It does not execute
experiments, allocate seeds, or establish cross-platform determinism. Volatile
timing and memory fields are intentionally excluded from the signature.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any, Mapping

IDENTITY_FIELDS = (
    "method_id", "condition_id", "budget_mode", "test_seed_block",
    "test_seed_manifest_sha256", "evaluation_world_manifest_sha256",
    "algorithm_seed", "wallclock_measurement_method",
)
COUNTER_FIELDS = (
    "training_env_steps", "training_episodes", "candidate_validation_episodes",
    "test_episodes", "posterior_mc_draws", "gp_objective_evaluations",
    "dp_states_expanded", "inference_actions", "search_simulations",
    "search_nodes_expanded", "native_work_unit", "native_work_count",
)


def _record_mapping(record: Any) -> Mapping[str, Any]:
    if hasattr(record, "as_dict") and callable(record.as_dict):
        record = record.as_dict()
    if not isinstance(record, Mapping):
        raise TypeError("record must be a mapping or ResourceRecord-like object")
    return record


def _canonical_digest(value: Any) -> str:
    try:
        encoded = json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ValueError(f"repeatability artifact is not canonical JSON: {exc}") from exc
    return hashlib.sha256(encoded).hexdigest()


def repeatability_signature(output: Any, record: Any) -> dict[str, Any]:
    """Return stable signature and explicit deterministic projection."""
    row = _record_mapping(record)
    missing_identity = [field for field in IDENTITY_FIELDS if field not in row]
    if missing_identity:
        raise ValueError(f"repeatability record missing identity fields: {missing_identity}")
    for field in ("method_id", "condition_id", "budget_mode", "test_seed_block"):
        if not isinstance(row[field], str) or not row[field].strip():
            raise ValueError(f"repeatability identity field {field} must be a non-empty string")
    for field in ("test_seed_manifest_sha256", "evaluation_world_manifest_sha256"):
        value = row[field]
        if (not isinstance(value, str) or len(value) != 64
                or any(char not in "0123456789abcdef" for char in value)):
            raise ValueError(f"repeatability identity field {field} must be lowercase SHA-256")
    seed = row["algorithm_seed"]
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("repeatability algorithm_seed must be a non-negative integer")
    clock_method = row["wallclock_measurement_method"]
    if clock_method is not None and (not isinstance(clock_method, str) or not clock_method.strip()):
        raise ValueError("wallclock_measurement_method must be a non-empty string or None")
    identity = {field: row[field] for field in IDENTITY_FIELDS}
    counters = {field: row.get(field) for field in COUNTER_FIELDS}
    for field in COUNTER_FIELDS:
        value = counters[field]
        if field == "native_work_unit":
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError("native_work_unit must be a non-empty string or None")
        elif value is not None and (
            isinstance(value, bool) or not isinstance(value, int) or value < 0
        ):
            raise ValueError(f"repeatability counter {field} must be a non-negative integer or None")
    if (counters["native_work_unit"] is None) != (counters["native_work_count"] is None):
        raise ValueError("native_work_unit and native_work_count must be supplied together")
    payload = {"identity": identity, "counters": counters, "output": output}
    digest = _canonical_digest(payload)
    return {
        "schema": "aether.repeatability-signature.v726",
        "sha256": digest,
        "identity": identity,
        "counters": counters,
        "volatile_fields_excluded": [
            "setup_seconds", "training_seconds", "tuning_seconds",
            "inference_seconds", "environment_seconds", "scoring_seconds",
            "validation_seconds", "test_seconds", "logging_seconds",
            "end_to_end_wall_seconds", "cpu_seconds", "gpu_seconds",
            "peak_rss_bytes", "peak_gpu_memory_bytes",
        ],
    }


def compare_repeatability_runs(
    first_output: Any, first_record: Any,
    second_output: Any, second_record: Any,
) -> dict[str, Any]:
    """Compare stable output/counter/seed identity across two run artifacts."""
    left = repeatability_signature(first_output, first_record)
    right = repeatability_signature(second_output, second_record)
    identity_mismatches = [
        field for field in IDENTITY_FIELDS
        if left["identity"][field] != right["identity"][field]
    ]
    status = "PASS" if not identity_mismatches and left["sha256"] == right["sha256"] else "MISMATCH"
    return {
        "schema": "aether.repeatability-comparison.v726",
        "status": status,
        "deterministic_match": status == "PASS",
        "identity_mismatches": identity_mismatches,
        "first_sha256": left["sha256"],
        "second_sha256": right["sha256"],
        "volatile_timing_and_memory_excluded": True,
        "interpretation": (
            "PASS means these two artifacts match on declared run identity, "
            "native counters, and canonicalized output. It is not independent "
            "replication, statistical reproducibility, or cross-platform proof."
        ),
    }
