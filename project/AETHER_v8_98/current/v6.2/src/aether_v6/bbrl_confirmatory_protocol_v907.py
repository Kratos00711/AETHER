"""Fail-closed confirmatory protocol and bounded-run admission (v9.07).

This module freezes operational safeguards without guessing the unresolved
allocation scope of the planned 500-MDP protocol. It does not execute BBRL.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass
import hashlib, json, math
from pathlib import Path
from typing import Any

SCHEMA = "aether.bbrl_confirmatory_protocol.v907"
PROTOCOL_ID = "AETHER-BBRL-CONFIRMATORY-500MDP-PENDING-SCOPE"
ALLOWED_ALGORITHMS = {"BEBAgent", "BFS3Agent"}
ALLOWED_PRIORS = {"accurate", "inaccurate"}

@dataclass(frozen=True)
class OperationalLimits:
    per_condition_wall_seconds: int = 300
    total_batch_wall_seconds: int = 3600
    max_infrastructure_retries: int = 1
    threads_per_condition: int = 1
    max_parallel_conditions: int = 1
    rss_sampling_interval_ms: int = 100

    def validate(self) -> None:
        for name in ("per_condition_wall_seconds", "total_batch_wall_seconds",
                     "threads_per_condition", "max_parallel_conditions", "rss_sampling_interval_ms"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f"{name} must be a positive integer")
        if self.per_condition_wall_seconds > self.total_batch_wall_seconds:
            raise ValueError("per-condition wall limit cannot exceed total batch limit")
        if isinstance(self.max_infrastructure_retries, bool) or not isinstance(self.max_infrastructure_retries, int) or self.max_infrastructure_retries < 0:
            raise ValueError("max_infrastructure_retries must be a non-negative integer")
        if self.max_parallel_conditions != 1:
            raise ValueError("confirmatory v9.07 protocol requires serial execution")


def canonical_sha256(value: Any) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return hashlib.sha256(raw).hexdigest()


def build_protocol(*, limits: OperationalLimits | None = None) -> dict:
    limits = limits or OperationalLimits()
    limits.validate()
    body = {
        "schema": SCHEMA,
        "protocol_id": PROTOCOL_ID,
        "status": "FROZEN_OPERATIONAL_GUARDRAILS_SCIENTIFIC_SCOPE_BLOCKED",
        "benchmark_target": {"mdp_count": 500, "allocation_scope": None,
                              "scope_status": "UNRESOLVED_REQUIRES_PRIMARY_PROTOCOL_CONFIRMATION"},
        "condition_requirements": {
            "algorithms": sorted(ALLOWED_ALGORITHMS),
            "priors": sorted(ALLOWED_PRIORS),
            "paired_seed_policy": "same_offline_seed_and_run_seed_within_each_algorithm_environment_parameter_prior_pair",
            "input_identity": "byte_identical_within_matched_prior_pair",
            "prior_identity": "distinct_hashed_artifact_per_prior",
            "execution_order": "deterministic_randomized_serial",
        },
        "result_admission": {"gamma": 0.95, "horizon": 250,
                             "safe_simulations": True, "trailing_bytes": 0,
                             "complete_mdp_and_reward_vector_counts_required": True},
        "limits": asdict(limits),
        "retry_policy": {"retry_only_infrastructure_failures": True,
                         "never_retry_scientific_or_parser_failure": True,
                         "retry_requires_new_attempt_id_and_preserved_failed_logs": True},
        "resource_policy": {"wall_time": "external_elapsed_measurement",
                             "cpu_time": "process_or_process_tree_measurement_with_method_recorded",
                             "rss": "sampled_process_tree_estimate_not_os_exact_high_water_mark",
                             "shared_native_work_counter": None},
        "claims_policy": ["smoke tests are not confirmatory evidence",
                          "wall time and CPU time are not algorithm-independent work units",
                          "no compute-normalized BEB-vs-BFS3 claim without a shared native counter",
                          "incomplete or malformed conditions are excluded from admitted results"],
    }
    return {**body, "protocol_sha256": canonical_sha256(body)}


def validate_protocol(protocol: dict) -> None:
    if protocol.get("schema") != SCHEMA:
        raise ValueError("unsupported protocol schema")
    body = {k: v for k, v in protocol.items() if k != "protocol_sha256"}
    if protocol.get("protocol_sha256") != canonical_sha256(body):
        raise ValueError("protocol hash mismatch")
    if protocol.get("benchmark_target", {}).get("mdp_count") != 500:
        raise ValueError("500-MDP target cannot be silently changed")
    if protocol.get("benchmark_target", {}).get("allocation_scope") is None:
        return
    if protocol["benchmark_target"]["allocation_scope"] not in {"per_condition", "per_environment", "total"}:
        raise ValueError("unsupported 500-MDP allocation scope")


def inspect_matrix_for_protocol(protocol: dict, plan: dict, *, observed_mdp_count: int | None,
                                artifact_bindings_admitted: bool) -> dict:
    validate_protocol(protocol)
    conditions = plan.get("conditions", [])
    ids = [c.get("condition_id") for c in conditions]
    reasons: list[str] = []
    if not conditions or len(ids) != len(set(ids)):
        reasons.append("matrix_empty_or_duplicate_condition_ids")
    algos = {c.get("algorithm") for c in conditions}
    if not ALLOWED_ALGORITHMS.issubset(algos):
        reasons.append("required_algorithm_missing")
    if not artifact_bindings_admitted:
        reasons.append("artifact_bindings_not_admitted")
    if protocol["benchmark_target"]["allocation_scope"] is None:
        reasons.append("500_mdp_allocation_scope_unresolved")
    if observed_mdp_count is None:
        reasons.append("observed_mdp_count_missing")
    elif isinstance(observed_mdp_count, bool) or not isinstance(observed_mdp_count, int) or observed_mdp_count <= 0:
        reasons.append("observed_mdp_count_invalid")
    elif observed_mdp_count != protocol["benchmark_target"]["mdp_count"]:
        reasons.append("observed_mdp_count_does_not_match_500_target")
    priors_by_algo: dict[str, set[str]] = {}
    for c in conditions:
        priors_by_algo.setdefault(c.get("algorithm", ""), set()).add(c.get("prior", ""))
    for algo in ALLOWED_ALGORITHMS.intersection(algos):
        if not ALLOWED_PRIORS.issubset(priors_by_algo.get(algo, set())):
            reasons.append(f"{algo}_prior_pair_incomplete")
    return {"schema": SCHEMA, "protocol_sha256": protocol["protocol_sha256"],
            "plan_sha256": plan.get("plan_sha256"), "condition_count": len(conditions),
            "observed_mdp_count": observed_mdp_count,
            "admitted": not reasons, "status": "ADMITTED" if not reasons else "BLOCKED",
            "blocking_reasons": reasons,
            "execution_authorized": not reasons,
            "note": "This is a pre-execution gate; it does not assert that any condition ran."}


def classify_failure(*, exit_code: int | None, timed_out: bool, parser_admitted: bool,
                     artifact_complete: bool) -> str:
    if timed_out:
        return "TIMED_OUT_NO_AUTOMATIC_RETRY"
    if exit_code is None or exit_code != 0:
        return "INFRASTRUCTURE_FAILURE_RETRY_ELIGIBLE_IF_BUDGET_REMAINS"
    if not artifact_complete or not parser_admitted:
        return "SCIENTIFIC_OR_PARSER_FAILURE_NO_RETRY"
    return "SUCCEEDED"


def remaining_budget_seconds(*, batch_started_monotonic: float, now_monotonic: float,
                              total_limit_seconds: int, condition_limit_seconds: int) -> int:
    if any(isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x)
           for x in (batch_started_monotonic, now_monotonic)):
        raise ValueError("monotonic timestamps must be finite numbers")
    if now_monotonic < batch_started_monotonic:
        raise ValueError("now_monotonic precedes batch start")
    if isinstance(total_limit_seconds, bool) or not isinstance(total_limit_seconds, int) or total_limit_seconds <= 0:
        raise ValueError("total_limit_seconds must be positive")
    if isinstance(condition_limit_seconds, bool) or not isinstance(condition_limit_seconds, int) or condition_limit_seconds <= 0:
        raise ValueError("condition_limit_seconds must be positive")
    elapsed = now_monotonic - batch_started_monotonic
    return max(0, min(condition_limit_seconds, int(total_limit_seconds - elapsed)))


def write_json_atomic(path: str | Path, payload: dict) -> str:
    target = Path(path); target.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(payload, sort_keys=True, indent=2) + "\n").encode()
    tmp = target.with_suffix(target.suffix + ".tmp")
    tmp.write_bytes(raw); tmp.replace(target)
    return hashlib.sha256(raw).hexdigest()
