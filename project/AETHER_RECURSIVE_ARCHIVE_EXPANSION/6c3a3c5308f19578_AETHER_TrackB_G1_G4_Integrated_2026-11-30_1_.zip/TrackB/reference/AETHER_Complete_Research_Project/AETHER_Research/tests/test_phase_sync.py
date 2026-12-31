from __future__ import annotations

import numpy as np
import pytest

from aether.envs import T1Config, T1RepeatedGame
from aether.estimators import (
    conditional_action_values,
    exact_fixed_continuation_q,
    posterior_mean_action_values,
    posterior_parameters,
)
from aether.oracles import T1ExactDP


@pytest.mark.parametrize("prior", [(1.0, 1.0, 1.0), (1.2, 1.0, 0.9)])
def test_phase1_oracle_and_phase2_posterior_mean_agree_at_one_step(prior):
    cfg = T1Config(horizon=1, prior=prior)
    oracle = T1ExactDP(cfg).solve()
    qbar = posterior_mean_action_values(cfg)
    assert oracle.value == pytest.approx(float(np.max(qbar)), abs=1e-14)
    assert oracle.first_action == int(np.argmax(qbar))


@pytest.mark.parametrize(
    "counts",
    [(0,) * 9, (1, 0, 0, 0, 0, 0, 0, 0, 0),
     (0, 1, 0, 0, 0, 0, 0, 0, 0),
     (0, 0, 0, 0, 0, 1, 0, 0, 0)],
)
def test_phase2_conditional_q_and_phase3_horizon_one_q_are_identical(counts):
    cfg = T1Config(horizon=4, prior=(1.2, 1.0, 0.9))
    theta = np.array([[0.2, 0.3, 0.5],
                      [0.5, 0.25, 0.25],
                      [0.1, 0.2, 0.7]])
    phase2_q = conditional_action_values(theta, cfg)
    phase3_q = np.array([
        exact_fixed_continuation_q(theta, cfg, counts, action, 1)
        for action in range(3)
    ])
    np.testing.assert_allclose(phase3_q, phase2_q, atol=1e-14)


def test_phase1_posterior_predictive_rows_match_shared_posterior_parameter_helper():
    cfg = T1Config(horizon=4, prior=(1.2, 1.0, 0.9))
    counts = (1, 2, 0, 0, 1, 0, 0, 0, 0)
    alpha = posterior_parameters(cfg, counts)
    game = T1RepeatedGame(cfg, seed=7)
    game.counts = counts
    for action in range(3):
        expected = alpha[action] / alpha[action].sum()
        np.testing.assert_allclose(game.posterior_predictive(action), expected, atol=1e-14)
