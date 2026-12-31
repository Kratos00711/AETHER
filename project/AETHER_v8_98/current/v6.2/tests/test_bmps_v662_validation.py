import numpy as np
import pytest

from aether_v6.bmps import (
    bmps_multi_features, bmps_multi_voc, exact_meta_dp,
    exact_meta_action, blinkered_action, run_bmps_multi_episode,
)
from aether_v6.bmps_grid_preflight_v662 import (
    candidate_log_cost_grid, preflight_bmps_grid,
)


def test_feature_state_rejects_nonfinite_beta_shapes():
    with pytest.raises(ValueError):
        bmps_multi_features([1.0, np.nan], [1.0, 1.0], 0.01, mc_samples=8)


def test_voc_rejects_nan_weights_and_invalid_cost():
    with pytest.raises(ValueError):
        bmps_multi_voc([1, 1], [1, 1], 0.01, (np.nan, 0.5, 0.5, 1.0), mc_samples=8)
    with pytest.raises(ValueError):
        bmps_multi_voc([1, 1], [1, 1], -0.01, (0.3, 0.4, 0.3, 1.0), mc_samples=8)


@pytest.mark.parametrize("alpha,beta", [([1.5, 1], [1, 1]), ([np.nan, 1], [1, 1]), ([1, 1], [1, 0])])
def test_exact_dp_rejects_non_integer_or_invalid_counts(alpha, beta):
    with pytest.raises(ValueError):
        exact_meta_dp(alpha, beta, 0.01, 4)


def test_exact_dp_rejects_negative_or_nonfinite_cost():
    for cost in (-0.1, np.nan, np.inf):
        with pytest.raises(ValueError):
            exact_meta_dp([1, 1], [1, 1], cost, 4)


def test_exact_action_and_blinkered_reject_invalid_remaining_or_cost():
    for fn in (exact_meta_action, blinkered_action):
        with pytest.raises(ValueError):
            fn([1, 1], [1, 1], 0.01, -1)
        with pytest.raises(ValueError):
            fn([1, 1], [1, 1], -0.01, 2)


def test_episode_rejects_nonfinite_weights():
    with pytest.raises(ValueError):
        run_bmps_multi_episode(4, (np.nan, 0.4, 0.6, 1.0), arms=2, mc_samples=8)


def test_candidate_grid_is_explicitly_a_proposal():
    costs = candidate_log_cost_grid(7)
    assert len(costs) == 7
    assert np.isclose(costs[0], 1e-4)
    assert np.isclose(costs[-1], 1e-1)
    report = preflight_bmps_grid(costs)
    assert report["classification"] == "NON_EXECUTING_DEVELOPMENT_PREFLIGHT_NOT_REPLICATION"
    assert report["proposed_protocol"]["cost_grid_status"] == "USER_OR_REVIEWER_SPECIFIED_NOT_ASSERTED_AS_PAPER_EXACT"
    assert report["workload"]["conditions"] == 28
    assert report["workload"]["episodes_per_condition"] == 37000
    assert report["workload"]["total_episodes"] == 1_036_000
    assert report["missing_comparators"] == ["DQN"]
    assert report["ready_for_paper_scale_execution"] is False


def test_preflight_rejects_costs_outside_paper_range_and_duplicate_costs():
    with pytest.raises(ValueError):
        preflight_bmps_grid([1e-5, 1e-2])
    with pytest.raises(ValueError):
        preflight_bmps_grid([1e-3, 1e-3])


def test_preflight_rejects_wrong_horizon_and_budget_shortlist():
    with pytest.raises(ValueError):
        preflight_bmps_grid([1e-3], horizon=24)
    with pytest.raises(ValueError):
        preflight_bmps_grid([1e-3], bo_iterations=3, selection_top_k=5)
