"""Fail-closed pairwise comparator eligibility for AETHER development studies.

This module deliberately does not convert heterogeneous native work counters
into a common scalar. A comparison is eligible only when its objective,
held-out estimand, evaluation-world manifest and budget basis align; differing
native units additionally require an explicit shared cost model for
simulation/joint budgets.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Iterable, Mapping

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_BUDGETS = {"equal_simulation", "equal_wallclock", "joint_cap"}


@dataclass(frozen=True)
class ComparatorEligibilitySpec:
    method_id: str
    objective_id: str
    evaluation_unit: str
    evaluation_world_manifest_sha256: str
    budget_mode: str
    native_work_unit: str
    cost_model_id: str | None = None
    hardware_fingerprint: str | None = None
    wallclock_measurement_method: str | None = None
    condition_id: str | None = None
    test_seed_block: str | None = None
    test_seed_manifest_sha256: str | None = None
    software_fingerprint: str | None = None
    algorithm_seed: int | None = None

    def validate(self) -> "ComparatorEligibilitySpec":
        for field in ("method_id", "objective_id", "evaluation_unit", "native_work_unit"):
            value = getattr(self, field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field} must be a non-empty string")
        if not isinstance(self.evaluation_world_manifest_sha256, str) or not _SHA256.fullmatch(
            self.evaluation_world_manifest_sha256
        ):
            raise ValueError("evaluation_world_manifest_sha256 must be lowercase SHA-256")
        if self.budget_mode not in _BUDGETS:
            raise ValueError(f"budget_mode must be one of {sorted(_BUDGETS)}")
        for field in ("cost_model_id", "hardware_fingerprint", "wallclock_measurement_method"):
            value = getattr(self, field)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"{field} must be a non-empty string or None")
        for field in ("condition_id", "test_seed_block", "software_fingerprint"):
            value = getattr(self, field)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"{field} must be a non-empty string or None")
        if self.test_seed_manifest_sha256 is not None and not _SHA256.fullmatch(self.test_seed_manifest_sha256):
            raise ValueError("test_seed_manifest_sha256 must be lowercase SHA-256 or None")
        if self.algorithm_seed is not None and (isinstance(self.algorithm_seed, bool)
                or not isinstance(self.algorithm_seed, int) or self.algorithm_seed < 0):
            raise ValueError("algorithm_seed must be a non-negative integer or None")
        if self.budget_mode == "equal_wallclock":
            if not self.hardware_fingerprint or not self.wallclock_measurement_method:
                raise ValueError("equal_wallclock requires hardware fingerprint and wallclock measurement method")
        return self


@dataclass(frozen=True)
class ComparatorEligibilityResult:
    eligible: bool
    reason_codes: tuple[str, ...]
    left_method_id: str
    right_method_id: str


def assess_pairwise_eligibility(
    left: ComparatorEligibilitySpec,
    right: ComparatorEligibilitySpec,
) -> ComparatorEligibilityResult:
    """Return a fail-closed eligibility decision; never infer missing parity."""
    left.validate()
    right.validate()
    reasons: list[str] = []
    for field, code in (
        ("objective_id", "OBJECTIVE_MISMATCH"),
        ("evaluation_unit", "EVALUATION_UNIT_MISMATCH"),
        ("evaluation_world_manifest_sha256", "WORLD_MANIFEST_MISMATCH"),
        ("budget_mode", "BUDGET_MODE_MISMATCH"),
    ):
        if getattr(left, field) != getattr(right, field):
            reasons.append(code)
    if left.budget_mode == "equal_simulation" or left.budget_mode == "joint_cap":
        if left.native_work_unit != right.native_work_unit:
            if not left.cost_model_id or left.cost_model_id != right.cost_model_id:
                reasons.append("HETEROGENEOUS_NATIVE_UNITS_WITHOUT_SHARED_COST_MODEL")
    # Optional matched-run identity fields become pairwise constraints when
    # either method declares them. This prevents a partial declaration from
    # silently weakening a matched-seed contract.
    for field, code in (
        ("condition_id", "CONDITION_ID_MISMATCH"),
        ("test_seed_block", "TEST_SEED_BLOCK_MISMATCH"),
        ("test_seed_manifest_sha256", "TEST_SEED_MANIFEST_MISMATCH"),
        ("software_fingerprint", "SOFTWARE_FINGERPRINT_MISMATCH"),
    ):
        left_value, right_value = getattr(left, field), getattr(right, field)
        if (left_value is not None or right_value is not None) and left_value != right_value:
            reasons.append(code)
    if left.budget_mode == "equal_wallclock":
        if left.hardware_fingerprint != right.hardware_fingerprint:
            reasons.append("HARDWARE_MISMATCH")
        if left.wallclock_measurement_method != right.wallclock_measurement_method:
            reasons.append("WALLCLOCK_MEASUREMENT_MISMATCH")
    return ComparatorEligibilityResult(
        eligible=not reasons,
        reason_codes=tuple(reasons),
        left_method_id=left.method_id,
        right_method_id=right.method_id,
    )



# Adapter-declared phase coverage. "single_call" families intentionally do not
# claim a full train/validate/test lifecycle. Optional phases are conditional
# on caller configuration (e.g. DQN checkpoint I/O).
LIFECYCLE_COVERAGE = {
    "bandit": {"scope": "decision_episode", "required_phases": ("setup", "inference", "environment", "scoring", "test"), "optional_phases": ()},
    "voc": {"scope": "planner_episode", "required_phases": ("setup", "inference", "environment", "scoring"), "optional_phases": ()},
    "bmps": {"scope": "multi_stage_protocol", "required_phases": ("tuning", "training", "validation", "test"), "optional_phases": ()},
    "bamcp": {"scope": "search_call", "required_phases": ("setup", "inference", "scoring"), "optional_phases": ()},
    "uct": {"scope": "search_call", "required_phases": ("setup", "inference", "scoring"), "optional_phases": ()},
    "exact_dp": {"scope": "solver_call", "required_phases": ("inference",), "optional_phases": ()},
    "dqn": {"scope": "train_and_heldout_evaluation", "required_phases": ("training", "test"), "optional_phases": ("setup", "logging")},
}


def lifecycle_coverage_for(family: str) -> dict[str, object]:
    """Return declared phase coverage; unknown families fail closed."""
    if family not in LIFECYCLE_COVERAGE:
        raise ValueError(f"unknown comparator family {family!r}")
    item = LIFECYCLE_COVERAGE[family]
    return {**item, "required_phases": tuple(item["required_phases"]),
            "optional_phases": tuple(item["optional_phases"])}

def eligible_pairs(specs: Iterable[ComparatorEligibilitySpec]):
    """Yield all eligible pairwise combinations with explicit decisions."""
    items = [spec.validate() for spec in specs]
    results = []
    for index, left in enumerate(items):
        for right in items[index + 1:]:
            results.append(assess_pairwise_eligibility(left, right))
    return tuple(results)


def validate_lifecycle_registry(adapter_registry: Mapping[str, object]) -> tuple[str, ...]:
    """Validate lifecycle declarations against the actual registered adapters.

    This checks registry completeness and schema consistency only. It does not
    prove that an adapter actually executes or measures every declared phase.
    """
    if not isinstance(adapter_registry, Mapping):
        raise TypeError("adapter_registry must be a mapping")
    adapter_families = set(adapter_registry)
    lifecycle_families = set(LIFECYCLE_COVERAGE)
    missing = sorted(adapter_families - lifecycle_families)
    stale = sorted(lifecycle_families - adapter_families)
    if missing or stale:
        raise ValueError(
            f"lifecycle registry mismatch: missing={missing}, stale={stale}"
        )
    for family in sorted(adapter_families):
        item = LIFECYCLE_COVERAGE[family]
        if not isinstance(item, dict):
            raise ValueError(f"{family}: lifecycle declaration must be a mapping")
        scope = item.get("scope")
        if not isinstance(scope, str) or not scope.strip():
            raise ValueError(f"{family}: scope must be a non-empty string")
        required = item.get("required_phases")
        optional = item.get("optional_phases")
        for name, phases in (("required_phases", required), ("optional_phases", optional)):
            if not isinstance(phases, tuple) or any(
                not isinstance(phase, str) or not phase.strip() for phase in phases
            ):
                raise ValueError(f"{family}: {name} must be a tuple of non-empty strings")
            if len(set(phases)) != len(phases):
                raise ValueError(f"{family}: {name} contains duplicate phases")
        if not required:
            raise ValueError(f"{family}: at least one required phase must be declared")
        overlap = sorted(set(required) & set(optional))
        if overlap:
            raise ValueError(f"{family}: phases cannot be both required and optional: {overlap}")
    return tuple(sorted(adapter_families))


def validate_recorded_lifecycle_phases(family: str, record) -> tuple[str, ...]:
    """Check that every required declared phase has an actual nonnegative record.

    Unlike registry validation, this inspects a completed ResourceRecord. It
    proves only that phase fields were populated, not that phase boundaries or
    the underlying algorithmic work are scientifically correct.
    """
    item = lifecycle_coverage_for(family)
    phase_fields = {
        "setup": "setup_seconds", "training": "training_seconds",
        "tuning": "tuning_seconds", "inference": "inference_seconds",
        "environment": "environment_seconds", "scoring": "scoring_seconds",
        "validation": "validation_seconds", "test": "test_seconds",
        "logging": "logging_seconds",
    }
    import math
    missing = []
    for phase in item["required_phases"]:
        field = phase_fields[phase]
        value = getattr(record, field, None)
        if (isinstance(value, bool) or not isinstance(value, (int, float))
                or not math.isfinite(float(value)) or value < 0):
            missing.append(f"{phase}:{field}")
    if missing:
        raise ValueError(f"{family}: required lifecycle phases not recorded: {missing}")
    return tuple(item["required_phases"])


def audit_lifecycle_phase_measurements(family: str, record) -> dict[str, object]:
    """Classify declared lifecycle phases: None=absent, numeric zero=measured zero."""
    import math
    item = lifecycle_coverage_for(family)
    fields = {"setup":"setup_seconds", "training":"training_seconds", "tuning":"tuning_seconds",
              "inference":"inference_seconds", "environment":"environment_seconds", "scoring":"scoring_seconds",
              "validation":"validation_seconds", "test":"test_seconds", "logging":"logging_seconds"}
    required=set(item["required_phases"]); optional=set(item["optional_phases"]); phases={}
    for phase,field in fields.items():
        value=getattr(record,field,None)
        if phase not in required and phase not in optional: status="not_declared"
        elif value is None: status="absent"
        elif isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(float(value)) or value<0: status="invalid"
        elif float(value)==0.0: status="measured_zero"
        else: status="measured_positive"
        phases[phase]={"field":field,"status":status,"seconds":value,
                       "requirement":"required" if phase in required else "optional" if phase in optional else "not_declared"}
    missing=[name for name in required if phases[name]["status"] in {"absent","invalid"}]
    if missing: raise ValueError(f"{family}: required lifecycle phase measurements missing or invalid: {sorted(missing)}")
    return {"family":family,"scope":item["scope"],"phases":phases,"required_phases_complete":True,
            "limitations":["Presence and numeric values do not prove correct timing boundaries or source-path coverage."]}
