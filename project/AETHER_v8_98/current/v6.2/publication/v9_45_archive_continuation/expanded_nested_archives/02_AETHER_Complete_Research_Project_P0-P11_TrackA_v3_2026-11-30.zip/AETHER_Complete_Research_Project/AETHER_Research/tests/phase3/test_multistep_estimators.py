from __future__ import annotations

import numpy as np
import pytest

from aether.envs import T1Config
from aether.estimators import (
    build_multistep_rollout_table, diagnose_multistep_table,
    exact_fixed_continuation_q,
)


def test_exact_multistep_q_horizon_one_matches_phase2_conditional_q():
    from aether.estimators import conditional_action_values
    cfg = T1Config(horizon=2)
    theta = np.array([[.2, .3, .5], [.5, .25, .25], [.1, .2, .7]])
    expected = conditional_action_values(theta, cfg)
    actual = [exact_fixed_continuation_q(theta, cfg, (0,) * 9, a, 1)
              for a in range(3)]
    np.testing.assert_allclose(actual, expected, atol=1e-14)


def test_exact_fixed_continuation_is_deterministic_and_finite():
    cfg = T1Config(horizon=3, prior=(1.2, 1.0, 0.9))
    theta = np.array([[.2, .3, .5], [.5, .25, .25], [.1, .2, .7]])
    q1 = exact_fixed_continuation_q(theta, cfg, (0,) * 9, 0, 3)
    q2 = exact_fixed_continuation_q(theta, cfg, (0,) * 9, 0, 3)
    assert q1 == q2
    assert np.isfinite(q1)
    assert -3 <= q1 <= 3


def test_multistep_rollouts_are_reproducible_and_paired():
    cfg = T1Config(horizon=3, prior=(1.2, 1.0, 0.9))
    a = build_multistep_rollout_table(cfg, horizon=3, n_models=12, n_rollouts=64, seed=8)
    b = build_multistep_rollout_table(cfg, horizon=3, n_models=12, n_rollouts=64, seed=8)
    np.testing.assert_array_equal(a.theta, b.theta)
    np.testing.assert_array_equal(a.rewards, b.rewards)
    np.testing.assert_allclose(a.covariance, np.swapaxes(a.covariance, 1, 2))
    assert a.rewards.shape == (12, 64, 3)
    assert a.exact_q.shape == (12, 3)


def test_rollout_estimates_converge_toward_exact_conditional_q():
    cfg = T1Config(horizon=3, prior=(1.2, 1.0, 0.9))
    table = build_multistep_rollout_table(cfg, horizon=3, n_models=48,
                                          n_rollouts=3000, seed=101)
    error = np.mean(np.abs(table.rollout_q - table.exact_q))
    assert error < 0.12


def test_multistep_diagnostic_separates_conditional_regret():
    cfg = T1Config(horizon=2, prior=(1.2, 1.0, 0.9))
    table = build_multistep_rollout_table(cfg, horizon=2, n_models=32,
                                          n_rollouts=256, seed=19)
    result = diagnose_multistep_table(table)
    assert result.mean_absolute_q_error >= 0
    assert result.conditional_rollout_regret >= 0
    assert 0 <= result.selection_error_rate <= 1
    assert np.isfinite(result.mean_off_diagonal_covariance)


def test_invalid_multistep_arguments_rejected():
    cfg = T1Config(horizon=2)
    theta = np.full((3, 3), 1/3)
    with pytest.raises(ValueError):
        exact_fixed_continuation_q(theta, cfg, (0,) * 9, 0, 0)
    with pytest.raises(ValueError):
        build_multistep_rollout_table(cfg, horizon=3)
    with pytest.raises(ValueError):
        build_multistep_rollout_table(cfg, horizon=1, n_models=1)
