"""Strict resource-accounting contracts for development comparator studies.

This module records a vector of algorithm-specific and end-to-end resource
measurements. It intentionally does not collapse unlike operations (e.g.
posterior draws, environment steps and DP states) into a fabricated scalar
"compute" unit. A comparison is eligible only when required measurements,
common test episodes/seeds, execution fingerprints and explicit shared caps
are present.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Mapping, Sequence
import math

COUNT_FIELDS = (
    "training_env_steps",
    "training_episodes",
    "candidate_validation_episodes",
    "test_episodes",
    "posterior_mc_draws",
    "gp_objective_evaluations",
    "dp_states_expanded",
    "inference_actions",
    "search_simulations",
    "search_nodes_expanded",
    "native_work_count",
)
TIME_FIELDS = (
    "setup_seconds",
    "training_seconds",
    "tuning_seconds",
    "inference_seconds",
    "environment_seconds",
    "scoring_seconds",
    "validation_seconds",
    "test_seconds",
    "logging_seconds",
    "end_to_end_wall_seconds",
    "cpu_seconds",
    "gpu_seconds",
)
MEMORY_FIELDS = ("peak_rss_bytes", "peak_gpu_memory_bytes")
RESOURCE_FIELDS = COUNT_FIELDS + TIME_FIELDS + MEMORY_FIELDS
PHASE_TIME_FIELDS = (
    "setup_seconds", "training_seconds", "tuning_seconds", "inference_seconds",
    "environment_seconds", "scoring_seconds", "validation_seconds",
    "test_seconds", "logging_seconds",
)


@dataclass(frozen=True)
class ResourceRecord:
    method_id: str
    condition_id: str
    budget_mode: str
    test_seed_block: str
    hardware_fingerprint: str
    software_fingerprint: str
    test_seed_manifest_sha256: str | None = None
    evaluation_world_manifest_sha256: str | None = None
    training_env_steps: int | None = None
    training_episodes: int | None = None
    candidate_validation_episodes: int | None = None
    test_episodes: int | None = None
    posterior_mc_draws: int | None = None
    gp_objective_evaluations: int | None = None
    dp_states_expanded: int | None = None
    inference_actions: int | None = None
    search_simulations: int | None = None
    search_nodes_expanded: int | None = None
    native_work_unit: str | None = None
    native_work_count: int | None = None
    setup_seconds: float | None = None
    training_seconds: float | None = None
    tuning_seconds: float | None = None
    inference_seconds: float | None = None
    environment_seconds: float | None = None
    scoring_seconds: float | None = None
    validation_seconds: float | None = None
    test_seconds: float | None = None
    logging_seconds: float | None = None
    end_to_end_wall_seconds: float | None = None
    cpu_seconds: float | None = None
    gpu_seconds: float | None = None
    peak_rss_bytes: int | None = None
    peak_gpu_memory_bytes: int | None = None
    cpu_measurement_method: str | None = None
    rss_measurement_method: str | None = None
    gpu_measurement_method: str | None = None
    wallclock_measurement_method: str | None = None
    phase_event_trace_json: str | None = None
    phase_event_trace_sha256: str | None = None
    algorithm_seed: int | None = None
    notes: str = ""

    def validate(self) -> "ResourceRecord":
        for name in ("method_id", "condition_id", "budget_mode", "test_seed_block",
                     "hardware_fingerprint", "software_fingerprint"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        for name in ("test_seed_manifest_sha256", "evaluation_world_manifest_sha256"):
            value = getattr(self, name)
            if value is not None and (not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value)):
                raise ValueError(f"{name} must be a lowercase SHA-256 hex digest or None")
        if self.budget_mode not in {"equal_simulation", "equal_wallclock", "joint_cap"}:
            raise ValueError("budget_mode must be equal_simulation, equal_wallclock, or joint_cap")
        for name in COUNT_FIELDS + MEMORY_FIELDS:
            value = getattr(self, name)
            if value is None:
                continue
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{name} must be a non-negative integer or None")
        for name in TIME_FIELDS:
            value = getattr(self, name)
            if value is None:
                continue
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and non-negative or None")
        if (self.native_work_unit is None) != (self.native_work_count is None):
            raise ValueError("native_work_unit and native_work_count must be supplied together")
        if self.native_work_unit is not None:
            if not isinstance(self.native_work_unit, str) or not self.native_work_unit.strip():
                raise ValueError("native_work_unit must be a non-empty string or None")
        # Enforce known adapter identities so a caller cannot relabel a VOC
        # computation count as a BAMCP/UCT simulation count.
        known_units = {
            "voc_static": "voc_leaf_computations",
            "voc_dynamic": "voc_leaf_computations",
            "bamcp_root_sampled_uct": "bamcp_root_simulations",
            "finite_horizon_uct": "finite_horizon_uct_simulations",
            "bandit_greedy": "greedy_posterior_mean_arm_evaluations",
            "bandit_thompson": "thompson_posterior_arm_draws",
            "bandit_ids": "ids_posterior_arm_draws",
            "bandit_vids": "ids_posterior_arm_draws",
            "bandit_kg": "kg_exact_arm_evaluations",
            "bmps_multi": "bmps_posterior_arm_draws",
            "bmps_multi_episode": "bmps_posterior_arm_draws",
            "bmps_gp_bo_tuning": "bmps_posterior_arm_draws",
            "bmps_multi_budget_protocol": "bmps_posterior_arm_draws",
            "exact_meta_dp": "exact_dp_memoized_states",
            "dqn_train_variant": "dqn_environment_steps",
            "dqn_evaluation_variant": "dqn_inference_decisions",
        }
        expected_unit = known_units.get(self.method_id)
        if expected_unit is not None and self.native_work_unit is not None and self.native_work_unit != expected_unit:
            raise ValueError(f"{self.method_id} requires native_work_unit={expected_unit}")
        expected_count_field = {
            "voc_static": "inference_actions", "voc_dynamic": "inference_actions",
            "bamcp_root_sampled_uct": "search_simulations",
            "finite_horizon_uct": "search_simulations",
            "bandit_greedy": "_native_count_checked_by_adapter",
            "bandit_thompson": "posterior_mc_draws",
            "bandit_ids": "posterior_mc_draws",
            "bandit_vids": "posterior_mc_draws",
            "bandit_kg": "_native_count_checked_by_adapter",
            "bmps_multi": "posterior_mc_draws",
            "bmps_multi_episode": "posterior_mc_draws",
            "bmps_gp_bo_tuning": "posterior_mc_draws",
            "bmps_multi_budget_protocol": "posterior_mc_draws",
            "exact_meta_dp": "dp_states_expanded",
            "dqn_train_variant": "training_env_steps",
            "dqn_evaluation_variant": "inference_actions",
        }.get(self.method_id)
        if expected_count_field is not None and self.native_work_count is not None:
            if expected_count_field != "_native_count_checked_by_adapter" and getattr(self, expected_count_field) != self.native_work_count:
                raise ValueError(f"{self.method_id} native_work_count must match {expected_count_field}")
            if expected_count_field == "_native_count_checked_by_adapter" and self.native_work_count < 1:
                raise ValueError(f"{self.method_id} native_work_count must be positive")
        for name in ("cpu_measurement_method", "rss_measurement_method",
                     "gpu_measurement_method", "wallclock_measurement_method"):
            value = getattr(self, name)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"{name} must be a non-empty string or None")
        if self.algorithm_seed is not None and (
            isinstance(self.algorithm_seed, bool) or not isinstance(self.algorithm_seed, int)
            or self.algorithm_seed < 0
        ):
            raise ValueError("algorithm_seed must be a non-negative integer or None")
        if (self.phase_event_trace_json is None) != (self.phase_event_trace_sha256 is None):
            raise ValueError("phase_event_trace_json and phase_event_trace_sha256 must be supplied together")
        if self.phase_event_trace_json is not None:
            if not isinstance(self.phase_event_trace_json, str) or not isinstance(self.phase_event_trace_sha256, str):
                raise ValueError("phase event trace fields must be strings")
            import json, hashlib
            try:
                events = json.loads(self.phase_event_trace_json)
            except Exception as exc:
                raise ValueError("phase_event_trace_json must contain valid JSON") from exc
            if not isinstance(events, list) or not events:
                raise ValueError("phase event trace must be a non-empty JSON list")
            required_event_fields = {"invocation_index", "phase_name", "start_offset_seconds", "end_offset_seconds",
                "duration_seconds", "status", "monotonic_clock", "monotonic_resolution_seconds",
                "process_cpu_seconds", "process_id", "exception_type", "measurement_scope"}
            previous_end = 0.0
            allowed_phases = {"setup", "training", "tuning", "inference", "environment", "scoring", "validation", "test", "logging"}
            for index, event in enumerate(events):
                if not isinstance(event, dict) or set(event) != required_event_fields:
                    raise ValueError("phase event trace contains malformed event fields")
                if event["invocation_index"] != index or isinstance(event["invocation_index"], bool):
                    raise ValueError("phase event invocation indices must be contiguous and ordered")
                if event["phase_name"] not in allowed_phases or event["status"] not in {"completed", "failed"}:
                    raise ValueError("phase event name or status is invalid")
                nums=(event["start_offset_seconds"],event["end_offset_seconds"],event["duration_seconds"],event["monotonic_resolution_seconds"])
                if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in nums):
                    raise ValueError("phase event timing values must be finite")
                start,end,duration,resolution=map(float,nums)
                if start < previous_end-1e-6 or end <= start or duration <= 0 or resolution <= 0:
                    raise ValueError("phase event intervals must be positive and sequential")
                if abs((end-start)-duration)>max(1e-6,duration*1e-6):
                    raise ValueError("phase event duration does not match interval")
                if event["monotonic_clock"]!="perf_counter":
                    raise ValueError("phase event clock must be perf_counter")
                if isinstance(event["process_id"],bool) or not isinstance(event["process_id"],int) or event["process_id"]<=0:
                    raise ValueError("phase event process_id must be positive")
                cpu=event["process_cpu_seconds"]
                if cpu is not None and (isinstance(cpu,bool) or not isinstance(cpu,(int,float)) or not math.isfinite(cpu) or cpu<0):
                    raise ValueError("phase event CPU time must be finite and non-negative")
                if event["status"]=="failed" and (not isinstance(event["exception_type"],str) or not event["exception_type"]):
                    raise ValueError("failed phase event must identify exception_type")
                if event["status"]=="completed" and event["exception_type"] is not None:
                    raise ValueError("completed phase event cannot identify an exception")
                if not isinstance(event["measurement_scope"],str) or not event["measurement_scope"]:
                    raise ValueError("phase event measurement_scope must be non-empty")
                previous_end=end
            canonical = json.dumps(events, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
            if hashlib.sha256(canonical).hexdigest() != self.phase_event_trace_sha256:
                raise ValueError("phase event trace checksum mismatch")
        # Component timing is a subset of end-to-end wall time; allow a small
        # rounding tolerance but reject internally impossible accounting.
        parts = [getattr(self, n) for n in PHASE_TIME_FIELDS]
        observed_phase_total = sum(x for x in parts if x is not None)
        if self.end_to_end_wall_seconds is not None:
            if observed_phase_total > self.end_to_end_wall_seconds + max(1e-6, 1e-6 * self.end_to_end_wall_seconds):
                raise ValueError("phase timing components exceed end_to_end_wall_seconds")
        return self

    def missing(self, required_fields: Sequence[str]) -> list[str]:
        unknown = set(required_fields) - set(RESOURCE_FIELDS)
        if unknown:
            raise ValueError(f"unknown resource fields: {sorted(unknown)}")
        return [field for field in required_fields if getattr(self, field) is None]

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ResourceCaps:
    """Shared per-run caps; None means that dimension is not capped."""
    training_env_steps: int | None = None
    training_episodes: int | None = None
    candidate_validation_episodes: int | None = None
    posterior_mc_draws: int | None = None
    gp_objective_evaluations: int | None = None
    dp_states_expanded: int | None = None
    inference_actions: int | None = None
    search_simulations: int | None = None
    search_nodes_expanded: int | None = None
    native_work_count: int | None = None
    end_to_end_wall_seconds: float | None = None
    cpu_seconds: float | None = None
    gpu_seconds: float | None = None
    peak_rss_bytes: int | None = None
    peak_gpu_memory_bytes: int | None = None

    def validate(self) -> "ResourceCaps":
        for name, value in asdict(self).items():
            if value is None:
                continue
            if name in COUNT_FIELDS or name in MEMORY_FIELDS:
                if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                    raise ValueError(f"cap {name} must be a non-negative integer or None")
            else:
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                    raise ValueError(f"cap {name} must be finite and non-negative or None")
        if all(getattr(self, f) is None for f in asdict(self)):
            raise ValueError("at least one shared resource cap must be specified")
        return self

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def audit_matched_comparison(
    records: Sequence[ResourceRecord],
    *,
    required_fields: Sequence[str],
    caps: ResourceCaps,
    minimum_methods: int = 2,
    expected_method_ids: Sequence[str] | None = None,
    converted_work_unit: str | None = None,
    converted_work_counts: Mapping[str, int] | None = None,
) -> dict[str, Any]:
    """Audit one condition/budget panel across methods without scalarizing cost.

    The comparison is eligible only if every method has complete required
    measurements, uses the same test seed block and test episode count, and
    shares hardware/software fingerprints. All records must fit the same
    explicit caps. This is a protocol preflight, not proof of scientific
    equivalence between unlike resource operations.
    """
    caps.validate()
    if isinstance(minimum_methods, bool) or not isinstance(minimum_methods, int) or minimum_methods < 2:
        raise ValueError("minimum_methods must be an integer >= 2")
    if len(records) < minimum_methods:
        raise ValueError(f"at least {minimum_methods} method records are required")
    validated = [r.validate() for r in records]
    mode = validated[0].budget_mode
    if mode == "equal_wallclock" and caps.end_to_end_wall_seconds is None:
        raise ValueError("equal_wallclock requires a shared end_to_end_wall_seconds cap")
    if mode == "equal_simulation" and caps.native_work_count is None:
        raise ValueError("equal_simulation requires a shared native_work_count cap")
    if mode == "joint_cap" and (caps.end_to_end_wall_seconds is None or caps.native_work_count is None):
        raise ValueError("joint_cap requires shared wall-clock and native_work_count caps")
    if mode == "equal_wallclock" and caps.native_work_count is not None:
        raise ValueError("native_work_count cap is only valid for a homogeneous native-unit panel")
    method_ids = [r.method_id for r in validated]
    if len(set(method_ids)) != len(method_ids):
        raise ValueError("exactly one aggregate record per method is required per panel")
    expected_ids = None
    if expected_method_ids is not None:
        if isinstance(expected_method_ids, (str, bytes)) or not isinstance(expected_method_ids, Sequence):
            raise ValueError("expected_method_ids must be a sequence of method IDs")
        if any(not isinstance(item, str) or not item.strip() for item in expected_method_ids):
            raise ValueError("expected_method_ids must contain non-empty strings")
        expected_ids = list(expected_method_ids)
        if not expected_ids or len(set(expected_ids)) != len(expected_ids):
            raise ValueError("expected_method_ids must be non-empty and unique")
        missing_ids = sorted(set(expected_ids) - set(method_ids))
        unexpected_ids = sorted(set(method_ids) - set(expected_ids))
        if missing_ids or unexpected_ids:
            raise ValueError(
                f"method roster mismatch: missing={missing_ids}, unexpected={unexpected_ids}"
            )
    native_units = {r.native_work_unit for r in validated}
    converted_counts = None
    if converted_work_counts is not None:
        if (not isinstance(converted_work_unit, str) or not converted_work_unit.strip()
                or not isinstance(converted_work_counts, Mapping)
                or set(converted_work_counts) != set(method_ids)):
            raise ValueError("converted work requires one common unit and one count per method")
        converted_counts = {}
        for method_id, value in converted_work_counts.items():
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError("converted work counts must be non-negative integers")
            converted_counts[method_id] = value
        if len(native_units) <= 1:
            raise ValueError("converted work is only valid for heterogeneous native-unit panels")
    elif converted_work_unit is not None:
        raise ValueError("converted_work_unit requires converted_work_counts")
    native_counter_fields = {
        "training_env_steps", "training_episodes", "candidate_validation_episodes",
        "posterior_mc_draws", "gp_objective_evaluations", "dp_states_expanded",
        "inference_actions", "search_simulations", "search_nodes_expanded",
        "native_work_count",
    }
    cap_fields = [name for name, cap in caps.as_dict().items() if cap is not None]
    requested_resource_fields = set(required_fields) | set(cap_fields)
    requires_native_semantics = (mode in {"equal_simulation", "joint_cap"} or
                                 bool(requested_resource_fields & native_counter_fields))
    if requires_native_semantics:
        if None in native_units:
            raise ValueError("native work-unit labels/counts are required for simulation or native-counter comparisons")
        if len(native_units) != 1 and converted_counts is None:
            raise ValueError("native work units differ across methods; an independently reviewed converted-work record is required")
    for field in ("condition_id", "budget_mode", "test_seed_block", "test_seed_manifest_sha256", "evaluation_world_manifest_sha256", "hardware_fingerprint", "software_fingerprint", "test_episodes"):
        values = {getattr(r, field) for r in validated}
        if len(values) != 1:
            raise ValueError(f"methods do not share {field}")
    if validated[0].test_seed_manifest_sha256 is None:
        raise ValueError("test_seed_manifest_sha256 is required for exact test-seed parity")
    if validated[0].evaluation_world_manifest_sha256 is None:
        raise ValueError("evaluation_world_manifest_sha256 is required for common evaluation-world parity")
    if validated[0].test_episodes is None:
        raise ValueError("test_episodes must be measured for every method")
    if validated[0].test_episodes < 1:
        raise ValueError("test_episodes must be positive")

    # Numeric CPU/RSS/GPU values are not comparable when measurement scopes
    # differ (e.g. direct-child fallback versus sampled process-tree sum).
    provenance_for_field = {
        "cpu_seconds": "cpu_measurement_method",
        "peak_rss_bytes": "rss_measurement_method",
        "peak_gpu_memory_bytes": "gpu_measurement_method",
    }
    requested_fields = set(required_fields) | set(cap_fields)
    for resource_field, provenance_field in provenance_for_field.items():
        if resource_field in requested_fields:
            provenance_values = {getattr(r, provenance_field) for r in validated}
            if None in provenance_values:
                raise ValueError(f"{provenance_field} is required when comparing {resource_field}")
            if len(provenance_values) != 1:
                raise ValueError(f"methods use different {provenance_field}; resource scopes are not comparable")

    required = list(dict.fromkeys(list(required_fields) + cap_fields))
    missing = {r.method_id: r.missing(required) for r in validated}
    cap_violations: dict[str, dict[str, dict[str, float | int]]] = {}
    for r in validated:
        violations: dict[str, dict[str, float | int]] = {}
        for field, cap in caps.as_dict().items():
            value = (converted_counts[r.method_id] if field == "native_work_count" and converted_counts is not None
                     else getattr(r, field))
            if cap is not None and value is not None and value > cap:
                violations[field] = {"observed": value, "cap": cap}
        if violations:
            cap_violations[r.method_id] = violations

    eligible = not any(missing.values()) and not cap_violations
    return {
        "status": "ELIGIBLE_FOR_REVIEW" if eligible else "INCOMPLETE_OR_OVER_BUDGET",
        "eligible": eligible,
        "condition_id": validated[0].condition_id,
        "budget_mode": validated[0].budget_mode,
        "test_seed_block": validated[0].test_seed_block,
        "test_seed_manifest_sha256": validated[0].test_seed_manifest_sha256,
        "evaluation_world_manifest_sha256": validated[0].evaluation_world_manifest_sha256,
        "test_episodes_per_method": validated[0].test_episodes,
        "methods": method_ids,
        "expected_methods": expected_ids,
        "roster_complete": expected_ids is None or set(method_ids) == set(expected_ids),
        "native_work_units": {r.method_id: r.native_work_unit for r in validated},
        "native_work_counts": {r.method_id: r.native_work_count for r in validated},
        "converted_work_unit": converted_work_unit,
        "converted_work_counts": converted_counts,
        "required_fields": required,
        "missing_measurements": missing,
        "cap_violations": cap_violations,
        "shared_caps": caps.as_dict(),
        "resource_vectors": {r.method_id: {f: getattr(r, f) for f in RESOURCE_FIELDS} for r in validated},
        "measurement_provenance": {r.method_id: {
            "cpu": r.cpu_measurement_method, "rss": r.rss_measurement_method,
            "gpu": r.gpu_measurement_method,
        } for r in validated},
        "interpretation": (
            "Eligibility means the records satisfy this declared comparison contract. "
            "It does not prove that unlike resource units are scientifically equivalent, "
            "that the algorithms are canonical, or that the comparison is confirmatory."
        ),
    }


def aggregate_phase_records(
    records: Sequence[ResourceRecord],
    *,
    pipeline_wall_seconds: float,
    additive_count_fields: Sequence[str] = (),
    single_phase_count_fields: Sequence[str] = (),
) -> ResourceRecord:
    """Combine sequential phase records into one method/panel record.

    `pipeline_wall_seconds` must be measured around the complete orchestration
    externally; it is never inferred by summing per-phase process durations.
    Count fields are only summed when explicitly listed and observed in every
    supplied phase record. Unknown measurements remain unknown.
    """
    if len(records) < 1:
        raise ValueError("at least one phase record is required")
    if isinstance(pipeline_wall_seconds, bool) or not isinstance(pipeline_wall_seconds, (int, float)) or not math.isfinite(pipeline_wall_seconds) or pipeline_wall_seconds < 0:
        raise ValueError("pipeline_wall_seconds must be finite and non-negative")
    validated = [r.validate() for r in records]
    for index, phase_record in enumerate(validated):
        populated_phases = [name for name in PHASE_TIME_FIELDS if getattr(phase_record, name) is not None]
        if len(populated_phases) != 1:
            raise ValueError(f"phase record {index} must populate exactly one phase-time field")
    first = validated[0]
    identity_fields = (
        "method_id", "condition_id", "budget_mode", "test_seed_block",
        "test_seed_manifest_sha256", "evaluation_world_manifest_sha256",
        "hardware_fingerprint", "software_fingerprint",
        "wallclock_measurement_method", "algorithm_seed",
    )
    for field in identity_fields:
        if len({getattr(r, field) for r in validated}) != 1:
            raise ValueError(f"phase records do not share {field}")
    additive = set(additive_count_fields)
    single_phase = set(single_phase_count_fields)
    unknown = (additive | single_phase) - set(COUNT_FIELDS)
    if unknown:
        raise ValueError(f"unknown count fields: {sorted(unknown)}")
    if additive & single_phase:
        raise ValueError("a count field cannot be both additive and single-phase")
    data = first.as_dict()
    # A single non-null value is retained for phase-specific counts; repeated
    # values must agree unless the caller explicitly declares the field additive.
    for field in COUNT_FIELDS:
        values = [getattr(r, field) for r in validated]
        observed = [v for v in values if v is not None]
        if field in additive:
            if len(observed) != len(validated):
                raise ValueError(f"cannot sum {field}: every phase record must measure it")
            data[field] = sum(observed)
        elif field in single_phase:
            if len(observed) != 1:
                raise ValueError(f"single-phase count {field} must be measured in exactly one phase")
            data[field] = observed[0]
        elif not observed or len(observed) != len(validated):
            data[field] = None
        elif len(set(observed)) == 1:
            data[field] = observed[0]
        else:
            raise ValueError(f"phase records disagree on non-additive count field {field}")
    # Native work counts are additive only under explicit caller declaration.
    native_counts = [r.native_work_count for r in validated]
    observed_native = [v for v in native_counts if v is not None]
    observed_native_pairs = [(r.native_work_unit, r.native_work_count) for r in validated
                             if r.native_work_unit is not None and r.native_work_count is not None]
    if "native_work_count" in additive:
        if len(observed_native) != len(validated):
            raise ValueError("cannot sum native_work_count: every phase record must measure it")
        data["native_work_count"] = sum(observed_native)
    elif "native_work_count" in single_phase:
        if len(observed_native) != 1:
            raise ValueError("single-phase native_work_count must be measured in exactly one phase")
        data["native_work_count"] = observed_native[0]
    elif not observed_native or len(observed_native) != len(validated):
        data["native_work_count"] = None
    elif len(set(observed_native)) == 1:
        data["native_work_count"] = observed_native[0]
    else:
        raise ValueError("phase records disagree on non-additive native_work_count")
    native_units = {unit for unit, _ in observed_native_pairs}
    if len(native_units) > 1:
        raise ValueError("phase records disagree on native_work_unit")
    data["native_work_unit"] = next(iter(native_units)) if data["native_work_count"] is not None and native_units else None
    # Phase durations are summed; whole-pipeline wall time is an independent input.
    for field in TIME_FIELDS:
        if field == "end_to_end_wall_seconds":
            data[field] = float(pipeline_wall_seconds)
            continue
        values = [getattr(r, field) for r in validated]
        if field in PHASE_TIME_FIELDS:
            observed_phase_values = [v for v in values if v is not None]
            data[field] = sum(observed_phase_values) if observed_phase_values else None
        elif field in {"cpu_seconds", "gpu_seconds"}:
            data[field] = sum(values) if all(v is not None for v in values) else None
        else:
            data[field] = sum(values) if all(v is not None for v in values) else None
    for field in MEMORY_FIELDS:
        values = [getattr(r, field) for r in validated]
        data[field] = max(values) if all(v is not None for v in values) else None
    notes = [r.notes.strip() for r in validated if r.notes.strip()]
    data["notes"] = " | ".join(notes + [
        "Aggregated phase records; phase durations summed, while end_to_end_wall_seconds "
        "was independently measured around the complete pipeline. Missing measurements "
        "were not imputed as zero."
    ])
    return ResourceRecord(**data).validate()


def source_protocol_facts() -> dict[str, Any]:
    """Facts explicitly reported for the Bernoulli multi-option paper panel."""
    return {
        "source": "Callaway et al. (2018), Learning to Select Computations, Section 4.2.1-4.2.2",
        "arms": [2, 3, 4, 5],
        "total_metalevel_actions": 25,
        "maximum_computations": 24,
        "computation_cost_range": [1e-4, 1e-1],
        "exact_discrete_cost_vector_reported_in_main_text": False,
        "bmps_training": {"bo_iterations": 10, "episodes_per_iteration": 1000},
        "bmps_candidate_selection": {"top_candidates": 5, "reported_additional_episodes": 5000,
                                   "per_candidate_interpretation_unambiguous": False},
        "dqn_training_env_steps": 5_000_000,
        "test_episodes_per_condition": 2000,
        "dqn_architecture_optimizer_replay_schedule_specified": False,
        "author_code_for_this_exact_2018_benchmark_verified": False,
        "cost_grid_status": "range_only_exact_vector_unresolved",
        "dqn_fidelity_status": "task_and_step_budget_source_defined_implementation_hyperparameters_unresolved",
    }
