from types import SimpleNamespace
import pytest
from aether_v6.comparator_eligibility_v714 import validate_recorded_lifecycle_phases


def test_record_validation_accepts_all_declared_required_phases():
    record = SimpleNamespace(
        setup_seconds=0.0, inference_seconds=0.1, environment_seconds=0.0,
        scoring_seconds=0.0, test_seconds=0.0,
    )
    assert validate_recorded_lifecycle_phases("bandit", record) == (
        "setup", "inference", "environment", "scoring", "test",
    )


def test_record_validation_rejects_missing_required_phase():
    record = SimpleNamespace(training_seconds=0.1, test_seconds=0.1)
    with pytest.raises(ValueError, match="required lifecycle phases not recorded"):
        validate_recorded_lifecycle_phases("bmps", record)


def test_record_validation_rejects_invalid_phase_measurement():
    record = SimpleNamespace(training_seconds=float("nan"), test_seconds=0.1)
    with pytest.raises(ValueError, match="required lifecycle phases not recorded"):
        validate_recorded_lifecycle_phases("dqn", record)
