import pytest
from aether.envs import T1Config, T1RepeatedGame


def test_contextual_posterior_predictive_and_update():
    game = T1RepeatedGame(T1Config(horizon=2), seed=4,
                         opponent_model=((0, 1, 0), (0, 0, 1), (1, 0, 0)))
    assert game.posterior_predictive(0) == pytest.approx((1/3, 1/3, 1/3))
    result = game.step(0)
    assert result.opponent_action == 1
    assert result.counts == (0, 1, 0, 0, 0, 0, 0, 0, 0)
    assert game.posterior_predictive(0) == pytest.approx((1/4, 2/4, 1/4))
    assert game.posterior_predictive(1) == pytest.approx((1/3, 1/3, 1/3))


def test_reward_is_agent_perspective_and_cyclic():
    game = T1RepeatedGame(T1Config(horizon=1), opponent_model=((0, 1, 0),)*3)
    assert game.step(0).reward == -1


def test_seed_reproduces_model_and_trajectory():
    g1, g2 = T1RepeatedGame(seed=91), T1RepeatedGame(seed=91)
    assert g1.opponent_model == g2.opponent_model
    assert [g1.step(a) for a in (0, 1, 2, 0)] == [g2.step(a) for a in (0, 1, 2, 0)]


def test_invalid_inputs_and_episode_completion():
    with pytest.raises(ValueError):
        T1Config(prior=(1, 0, 1))
    with pytest.raises(ValueError):
        T1RepeatedGame(opponent_model=((0.2, 0.2, 0.2),)*3)
    game = T1RepeatedGame(T1Config(horizon=1), opponent_model=((1, 0, 0),)*3)
    with pytest.raises(ValueError):
        game.step(3)
    game.step(0)
    with pytest.raises(RuntimeError):
        game.step(0)


def test_reset_clears_observation_counts_and_reward():
    game = T1RepeatedGame(T1Config(horizon=2), opponent_model=((1, 0, 0),)*3)
    game.step(1)
    game.reset()
    assert game.counts == (0,)*9
    assert game.round_index == 0
    assert game.total_reward == 0


def test_nonfinite_probability_and_boolean_action_are_rejected():
    with pytest.raises(ValueError):
        T1RepeatedGame(opponent_model=((float('nan'), 0, 0),)*3)
    game = T1RepeatedGame(T1Config(horizon=1), opponent_model=((1, 0, 0),)*3)
    with pytest.raises(ValueError):
        game.step(True)


def test_boolean_prior_payoff_and_opponent_probabilities_are_rejected():
    with pytest.raises(ValueError):
        T1Config(prior=(True, 1.0, 1.0))
    with pytest.raises(ValueError):
        T1Config(payoff=((False, -1.0, 1.0), (1.0, 0.0, -1.0), (-1.0, 1.0, 0.0)))
    with pytest.raises(ValueError):
        T1RepeatedGame(opponent_model=((True, 0.0, 0.0),) * 3)
