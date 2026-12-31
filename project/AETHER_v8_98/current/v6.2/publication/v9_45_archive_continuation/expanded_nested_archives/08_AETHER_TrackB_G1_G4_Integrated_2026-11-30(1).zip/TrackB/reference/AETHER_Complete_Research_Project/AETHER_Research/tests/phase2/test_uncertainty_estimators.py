from __future__ import annotations

import numpy as np
import pytest

from aether.envs import T1Config
from aether.estimators import (
    action_selection_regret, build_rollout_table,
    computational_regret_from_rollouts, conditional_action_values, crr, crr_diagnostics,
    estimate_evpi, posterior_mean_action_values, posterior_parameters,
)


def test_posterior_parameters_add_only_observed_context_counts():
    cfg = T1Config()
    alpha = posterior_parameters(cfg, (1, 2, 0, 0, 0, 0, 0, 0, 0))
    np.testing.assert_allclose(alpha[0], [2, 3, 1])
    np.testing.assert_allclose(alpha[1:], np.ones((2, 3)))


def test_conditional_q_matches_manual_expected_payoff():
    cfg = T1Config(horizon=1)
    theta = np.array([[.2, .3, .5], [.5, .25, .25], [.1, .2, .7]])
    expected = np.array([.2, .25, .1])
    np.testing.assert_allclose(conditional_action_values(theta, cfg), expected)


def test_posterior_mean_q_is_analytic_and_symmetric_at_root():
    q = posterior_mean_action_values(T1Config(horizon=1))
    np.testing.assert_allclose(q, [0.0, 0.0, 0.0], atol=1e-15)


def test_rollout_table_reproducible_and_retains_action_covariance():
    cfg = T1Config(horizon=1)
    a = build_rollout_table(cfg, n_models=32, n_rollouts=128, seed=42)
    b = build_rollout_table(cfg, n_models=32, n_rollouts=128, seed=42)
    np.testing.assert_array_equal(a.theta, b.theta)
    np.testing.assert_array_equal(a.rewards, b.rewards)
    assert a.rewards.shape == (32, 128, 3)
    assert a.covariance.shape == (32, 3, 3)
    assert np.all(np.isfinite(a.covariance))
    assert np.allclose(a.covariance, np.swapaxes(a.covariance, 1, 2))


def test_evpi_nested_is_nonnegative_up_to_roundoff_and_plugin_zero():
    cfg = T1Config(horizon=1)
    theta = np.random.default_rng(8).dirichlet([1, 1, 1], size=(5000, 3))
    estimates = estimate_evpi(theta, cfg)
    assert abs(estimates.plugin) < 1e-12
    assert estimates.nested_mc >= -1e-12
    assert estimates.posterior_evpi_mc_reference == estimates.nested_mc


def test_action_selection_regret_uses_true_q_of_selected_action():
    true_q = np.array([[1.0, 0.0, -1.0], [0.0, 2.0, 1.0]])
    estimated = np.array([[0.0, 2.0, -1.0], [3.0, 2.0, 1.0]])
    np.testing.assert_allclose(action_selection_regret(true_q, estimated), [1.0, 2.0])


def test_rollout_computational_regret_is_nonnegative_and_bounded():
    table = build_rollout_table(T1Config(horizon=1), n_models=80, n_rollouts=40, seed=3)
    regret = computational_regret_from_rollouts(table, T1Config(horizon=1))
    assert isinstance(regret, float)
    assert regret >= 0
    assert regret <= 0.5 + 1e-12


def test_crr_approved_edge_convention_preserves_raw_evpi_and_flags_clipping():
    assert crr(1.0, 3.0) == pytest.approx(.25)
    clipped = crr_diagnostics(1.0, -0.5)
    assert clipped.raw_evpi == pytest.approx(-0.5)
    assert clipped.operational_evpi == 0.0
    assert clipped.crr == 1.0
    assert clipped.status == "negative_finite_sample_evpi_clipped"
    zero = crr_diagnostics(0.0, 0.0)
    assert zero.crr == 0.0
    assert zero.status == "zero_total_regret"
    with pytest.raises(ValueError):
        crr(-2.0, 3.0)


def test_crr_rejects_nonfinite_components_and_negative_computational_regret():
    for values in ((float("nan"), 1.0), (1.0, float("inf")), (-1e-15, 1.0)):
        with pytest.raises(ValueError):
            crr(*values)


def test_invalid_theta_and_sample_shapes_rejected():
    with pytest.raises(ValueError):
        conditional_action_values(np.ones((3, 3)) * 2)
    with pytest.raises(ValueError):
        estimate_evpi(np.ones((3, 3)))


def test_invalid_rollout_sizes_rejected():
    with pytest.raises(ValueError):
        build_rollout_table(n_models=0)


def test_evpi_uses_analytic_posterior_mean_not_sample_mean():
    cfg = T1Config(horizon=1)
    theta = np.random.default_rng(19).dirichlet([1, 1, 1], size=(4000, 3))
    estimates = estimate_evpi(theta, cfg)
    # Symmetric cyclic payoff and symmetric prior imply exact posterior mean Q = 0.
    np.testing.assert_allclose(estimates.posterior_mean_q, [0.0, 0.0, 0.0], atol=1e-15)
    assert estimates.nested_mc == pytest.approx(np.max(conditional_action_values(theta, cfg), axis=1).mean())
    assert estimates.split_sample == pytest.approx(estimates.nested_mc)


def test_posterior_counts_reject_fractional_and_boolean_values():
    with pytest.raises(ValueError):
        posterior_parameters(T1Config(), (1.5,) + (0,) * 8)
    with pytest.raises(ValueError):
        posterior_parameters(T1Config(), (True,) + (0,) * 8)


def test_computational_regret_is_not_clairvoyant_regret():
    from aether.estimators import RolloutTable
    cfg = T1Config(horizon=1, prior=(1.0, 1.0, 1.0))
    # Exact posterior-predictive Q values tie at zero. Even if sampled latent
    # models have different clairvoyant best actions, choosing any action has
    # zero computational regret under the posterior-predictive objective.
    theta = np.array([[[1., 0., 0.], [0., 1., 0.], [0., 0., 1.]]])
    true_q = conditional_action_values(theta, cfg)
    rewards = np.zeros((1, 2, 3))
    rollout_means = np.array([[1., -1., 0.]])
    covariance = np.zeros((1, 3, 3))
    table = RolloutTable(theta, true_q, rewards, rollout_means, covariance)
    assert computational_regret_from_rollouts(table, cfg) == pytest.approx(0.0)


def test_evpi_uses_supplied_posterior_counts_for_analytic_baseline():
    cfg = T1Config(horizon=1, prior=(1.0, 1.0, 1.0))
    counts = (3, 0, 0, 0, 0, 0, 0, 0, 0)
    theta = np.random.default_rng(27).dirichlet([4, 1, 1], size=(2000, 3))
    estimate = estimate_evpi(theta, cfg, counts=counts)
    expected = posterior_mean_action_values(cfg, counts)
    np.testing.assert_allclose(estimate.posterior_mean_q, expected, atol=1e-15)
    assert estimate.nested_mc == pytest.approx(
        np.max(conditional_action_values(theta, cfg), axis=1).mean() - np.max(expected))


def test_computational_regret_penalizes_wrong_posterior_predictive_action():
    from aether.estimators import RolloutTable
    cfg = T1Config(horizon=1, prior=(1.1, 1.0, 1.0))
    theta = np.full((1, 3, 3), 1.0 / 3.0)
    true_q = conditional_action_values(theta, cfg)
    rewards = np.zeros((1, 2, 3))
    rollout_means = np.array([[1.0, 0.0, -1.0]])
    table = RolloutTable(theta, true_q, rewards, rollout_means, np.zeros((1, 3, 3)))
    assert computational_regret_from_rollouts(table, cfg) == pytest.approx(0.1 / 3.1)



def test_evpi_two_half_replication_matches_pooled_for_odd_sample_count():
    cfg = T1Config(horizon=1)
    theta = np.random.default_rng(123).dirichlet([1.0, 1.0, 1.0], size=(5, 3))
    estimates = estimate_evpi(theta, cfg)
    assert estimates.split_sample == pytest.approx(estimates.nested_mc, abs=1e-15)
