import numpy as np
import pytest
from aether.envs.t1_repeated_game import T1Config
from aether.planners.ids import dirichlet_categorical_information_gain, select_ids_action


def test_dirichlet_categorical_information_gain_is_nonnegative_and_bounded():
    for alpha in (np.array([1.,1.,1.]), np.array([20.,2.,1.]), np.array([.1,.1,.1])):
        value = dirichlet_categorical_information_gain(alpha)
        assert value >= 0
        assert np.isfinite(value)


def test_ids_action_is_valid_and_returns_finite_diagnostics():
    decision = select_ids_action(T1Config(horizon=6, prior=(1.1,1.0,1.0)), (0,)*9)
    assert decision.action in range(3)
    assert all(np.isfinite(x) for x in decision.information_gain)
    assert all(x >= 0 for x in decision.expected_regret)


def test_ids_rejects_invalid_counts():
    with pytest.raises(ValueError):
        select_ids_action(T1Config(), (-1,)*9)
