import pytest
from aether_v6.bmps_horizon_aware_reference_v925 import (
    choose_horizon_aware_reference_action, audit_horizon_aware_agreement,
)


def test_reference_stops_when_no_computations_remain():
    out = choose_horizon_aware_reference_action([1, 1], [1, 1], 0.01, 0)
    assert out["action"] is None
    assert out["action_label"] == "STOP"
    assert out["total_actions_including_stop"] == 1


def test_reference_action_can_depend_on_horizon():
    short = choose_horizon_aware_reference_action([1, 1], [1, 1], 0.02, 0)
    longer = choose_horizon_aware_reference_action([1, 1], [1, 1], 0.02, 1)
    assert short["action_label"] == "STOP"
    assert longer["action_label"].startswith("COMPUTE_ARM_")
    assert longer["bellman_value"] >= short["bellman_value"]


def test_reference_horizon_increases_computation_opportunity_not_cost_free_reward():
    a = choose_horizon_aware_reference_action([1, 1], [1, 1], 0.02, 1)
    b = choose_horizon_aware_reference_action([1, 1], [1, 1], 0.02, 2)
    assert b["bellman_value"] >= a["bellman_value"]


def test_audit_reports_candidate_oracle_agreement_and_limits():
    out = audit_horizon_aware_agreement(
        states=[{"name": "symmetric", "alpha": [1, 1], "beta": [1, 1]}],
        costs=(0.02,), horizons=(0, 1), mc_samples=128, candidate_seed=9,
    )
    assert out["summary"]["cells"] == 2
    assert out["summary"]["horizon_sensitive_slices"] == 1
    assert "No confirmatory seeds" in " ".join(out["limitations"])


@pytest.mark.parametrize("remaining", [-1, 1.5, True])
def test_invalid_remaining_rejected(remaining):
    with pytest.raises(ValueError):
        choose_horizon_aware_reference_action([1, 1], [1, 1], 0.01, remaining)
