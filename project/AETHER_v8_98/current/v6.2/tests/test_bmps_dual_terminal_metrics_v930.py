import numpy as np
import pytest
from aether_v6.bmps import terminal_reward_metrics


def test_dual_metrics_use_same_posterior_selected_arm():
    got = terminal_reward_metrics([2, 8], [8, 2], [0.9, 0.3])
    assert got["selected_arm"] == 1
    assert got["posterior_expected_reward"] == pytest.approx(0.8)
    assert got["latent_world_expected_reward"] == pytest.approx(0.3)
    assert got["policy_information"] == "alpha,beta"
    assert got["evaluator_only_information"] == "theta"
    assert "no_sampled_terminal_reward" in got["reward_semantics"]


@pytest.mark.parametrize("theta", [[0.2], [0.2, 1.1], [0.2, float("nan")], [[0.2, 0.3]]])
def test_dual_metrics_reject_invalid_latent_vector(theta):
    with pytest.raises(ValueError):
        terminal_reward_metrics([1, 1], [1, 1], theta)


def test_dual_metrics_tie_break_is_numpy_first_index():
    got = terminal_reward_metrics([2, 2], [2, 2], [0.1, 0.9])
    assert got["selected_arm"] == 0
    assert got["posterior_expected_reward"] == pytest.approx(0.5)
    assert got["latent_world_expected_reward"] == pytest.approx(0.1)
