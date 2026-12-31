import numpy as np
import pytest

torch = pytest.importorskip("torch")
from aether_v6.bmps_dqn_v663 import DQNConfig, BernoulliMetaDQN, encode_belief


def tiny_config(arms=2):
    return DQNConfig(arms=arms, horizon=4, hidden_sizes=(16,), learning_rate=1e-3,
                     replay_capacity=128, batch_size=8, warmup_steps=8,
                     target_update_interval=10, epsilon_decay_steps=20, train_steps=50)


def test_encode_belief_shape_and_scaling():
    x = encode_belief([1, 2], [3, 4], 2, 4)
    assert x.shape == (5,)
    np.testing.assert_allclose(x, [0.25, 0.5, 0.75, 1.0, 0.5])


@pytest.mark.parametrize("args", [([1], [1, 2], 1, 4), ([0, 1], [1, 1], 1, 4),
                                    ([1, 1], [1, 1], -1, 4), ([1, 1], [1, 1], 1, 1)])
def test_encode_rejects_invalid_belief_or_horizon(args):
    with pytest.raises(ValueError):
        encode_belief(*args)


def test_action_mask_forced_stop_at_zero_remaining():
    agent = BernoulliMetaDQN(tiny_config(), seed=2)
    assert agent.act([1, 1], [1, 1], 0) == 2


def test_training_smoke_and_valid_action_learning():
    agent = BernoulliMetaDQN(tiny_config(), seed=7)
    summary = agent.train(cost=0.02, steps=80)
    assert summary["steps_executed"] == 80
    assert summary["episodes_completed"] > 0
    assert agent.gradient_steps > 0
    assert agent.act([1, 1], [1, 1], 0) == 2


def test_eval_outputs_finite_and_respects_horizon():
    agent = BernoulliMetaDQN(tiny_config(), seed=3)
    agent.train(cost=0.01, steps=40)
    result = agent.evaluate(cost=0.01, episodes=12, seed=9)
    assert len(result["returns"]) == 12
    assert np.all(np.isfinite(result["returns"]))
    assert len(result["metalevel_returns"]) == 12
    assert np.all(np.isfinite(result["metalevel_returns"]))
    assert result["evaluation_score_definition"] == "max_posterior_mean_minus_accumulated_computation_cost"
    assert np.isfinite(result["mean_metalevel_return"])
    assert 0 <= result["mean_computations"] <= 3


def test_config_rejects_invalid_batch_and_schedule():
    with pytest.raises(ValueError):
        DQNConfig(arms=2, batch_size=101, replay_capacity=100).validate()
    with pytest.raises(ValueError):
        DQNConfig(arms=2, epsilon_start=0.1, epsilon_end=0.9).validate()
