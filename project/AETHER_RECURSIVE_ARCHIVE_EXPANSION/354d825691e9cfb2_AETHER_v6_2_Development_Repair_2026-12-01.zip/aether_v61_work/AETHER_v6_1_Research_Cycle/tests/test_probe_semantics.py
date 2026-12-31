import math

import pytest

from aether_v6.arena import (
    Action, StatefulSpec, StatefulArena, beta_binomial_probabilities,
    transition, ExactStatefulDP, depth_d_expectimax_action
)
from aether_v6.arena_chain import ChainSpec, chain_transition


def test_beta_binomial_predictive_distribution_is_normalized_and_has_correct_mean():
    alpha, beta, n = 2.0, 3.0, 4
    probabilities = beta_binomial_probabilities(alpha, beta, n)
    assert sum(probabilities) == pytest.approx(1.0)
    assert sum(k * p for k, p in enumerate(probabilities)) == pytest.approx(n * alpha / (alpha + beta))


def test_probe_returns_batch_information_not_one_harvest_observation():
    spec = StatefulSpec("probe-batch", horizon=4, priors=((2., 2.), (2., 2.)),
                        probe_batch_size=3)
    state = ((0., 0., 0., 0.), 0)
    next_state, reward = transition(spec, state, Action("probe", 0), 2)
    assert next_state[0] == (2., 1., 0., 0.)
    assert reward == pytest.approx(-spec.probe_cost)


def test_probe_rejects_outcome_outside_batch():
    spec = StatefulSpec("probe-range", horizon=4, priors=((2., 2.), (2., 2.)))
    state = ((0., 0., 0., 0.), 0)
    with pytest.raises(ValueError):
        transition(spec, state, Action("probe", 0), spec.probe_batch_size + 1)


def test_environment_probe_samples_a_batch():
    spec = StatefulSpec("probe-env", horizon=3, priors=((2., 2.), (2., 2.)),
                        probe_batch_size=3)
    env = StatefulArena(spec, seed=10, theta=(0.8, 0.2))
    outcome, reward, done = env.step(Action("probe", 0))
    assert 0 <= outcome <= 3
    assert reward == pytest.approx(-spec.probe_cost)
    assert env.counts[0] + env.counts[1] == 3


def test_exact_dp_and_expectimax_accept_batch_probe_semantics():
    spec = StatefulSpec("probe-dp", horizon=4, priors=((2., 2.), (2., 2.)),
                        probe_batch_size=3)
    dp = ExactStatefulDP(spec)
    values = dp.action_values((0., 0., 0., 0.), 0, 4)
    assert all(math.isfinite(value) for value in values.values())
    action = depth_d_expectimax_action(spec, (0., 0., 0., 0.), 0, 4, 2)
    assert action in values


def test_chain_probe_uses_same_batch_information_contract():
    spec = ChainSpec("chain-probe", horizon=4, priors=((2., 2.), (2., 2.)),
                     probe_batch_size=3)
    state = ((0., 0., 0., 0.), 0, 0)
    next_state, _ = chain_transition(spec, state, Action("probe", 1), 1)
    assert next_state[0] == (0., 0., 1., 2.)


def test_exact_bayesian_dp_rejects_discounted_pseudo_counts():
    spec = StatefulSpec("discounted", horizon=3, priors=((2., 2.), (2., 2.)),
                        learning_rate=0.9)
    with pytest.raises(ValueError, match="learning_rate=1"):
        ExactStatefulDP(spec)
