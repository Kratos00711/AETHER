import numpy as np
import pytest

from aether_v6.aether_bmps_adapter_v919 import choose_aether_bmps_action
from aether_v6.bmps import exact_meta_dp, bmps_multi_features


def test_candidate_adapter_is_reproducible_and_policy_visible_only():
    x = choose_aether_bmps_action([1, 1], [1, 1], 0.001, 4,
                                  mc_samples=2048, seed=123)
    y = choose_aether_bmps_action([1, 1], [1, 1], 0.001, 4,
                                  mc_samples=2048, seed=123)
    assert x == y
    assert x.action in (0, 1, None)
    assert x.diagnostics["latent_information_access"] is False
    assert x.diagnostics["policy_information"] == (
        "public Beta posterior alpha/beta, cost, remaining horizon"
    )


def test_zero_remaining_returns_stop_without_sampling():
    out = choose_aether_bmps_action([1, 1], [1, 1], 0.01, 0,
                                    mc_samples=128, seed=1)
    assert out.action is None
    assert out.diagnostics["reason"] == "computation_horizon_exhausted"


def test_low_cost_symmetric_state_has_positive_probe_value():
    out = choose_aether_bmps_action([1, 1], [1, 1], 1e-5, 4,
                                    mc_samples=8192, seed=42)
    assert out.action in (0, 1)
    assert out.expected_evpi_reduction > 0
    assert out.rate > 1


@pytest.mark.parametrize("alpha,beta,cost,remaining,samples,seed", [
    ([1, 0], [1, 1], 0.01, 2, 128, 0),
    ([1, 1], [1], 0.01, 2, 128, 0),
    ([1, 1], [1, 1], 0.0, 2, 128, 0),
    ([1, 1], [1, 1], -0.1, 2, 128, 0),
    ([1, 1], [1, 1], 0.01, -1, 128, 0),
    ([1, 1], [1, 1], 0.01, 2, 32, 0),
    ([1, 1], [1, 1], 0.01, 2, 128, -1),
])
def test_candidate_adapter_rejects_invalid_inputs(alpha,beta,cost,remaining,samples,seed):
    with pytest.raises(ValueError):
        choose_aether_bmps_action(alpha,beta,cost,remaining,
                                  mc_samples=samples,seed=seed)


def test_evpi_reduction_matches_one_step_bayes_value_of_computation():
    alpha, beta, cost = [1, 1], [1, 1], 0.01
    out = choose_aether_bmps_action(alpha, beta, cost, 1,
                                    mc_samples=50000, seed=2026)
    exact = exact_meta_dp(alpha, beta, cost, horizon=2)
    stop = max(a/(a+b) for a,b in zip(alpha,beta))
    # Exact DP value improvement is the optimal one-step expected posterior
    # reward improvement net of cost; recover the gross information value.
    exact_gross_voi = exact["value"] - stop + cost
    assert abs(out.expected_evpi_reduction - exact_gross_voi) < 0.01
    bmps_voi, _, _ = bmps_multi_features(alpha, beta, cost,
                                         mc_samples=50000, seed=77)
    assert np.allclose(
        [x["estimated_evpi_reduction"] for x in out.diagnostics["per_arm"]],
        bmps_voi, atol=0.01, rtol=0.0
    )
