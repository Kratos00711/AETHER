import math
import pytest
from aether_v6.uct_mcts import run_uct, exact_finite_horizon_value


class TinyTree:
    """Finite stochastic tree with a known two-step optimum."""
    def actions(self, s):
        return {"root": ("safe", "risky"), "safe": ("finish",),
                "risky_good": ("finish",), "risky_bad": ("finish",)}.get(s, ())

    def transitions(self, s, a):
        if s == "root" and a == "safe":
            return [(1.0, 0.0, "safe")]
        if s == "root" and a == "risky":
            return [(0.5, 0.0, "risky_good"), (0.5, 0.0, "risky_bad")]
        if a == "finish" and s == "safe":
            return [(1.0, 0.4, "terminal")]
        if a == "finish" and s == "risky_good":
            return [(1.0, 1.0, "terminal")]
        if a == "finish" and s == "risky_bad":
            return [(1.0, 0.0, "terminal")]
        raise AssertionError((s, a))

    def terminal_value(self, s):
        return 0.0


def test_exact_dp_value_and_action():
    v, a = exact_finite_horizon_value(TinyTree(), "root", 2)
    assert v == pytest.approx(0.5)
    assert a == "risky"


def test_uct_persistent_tree_and_root_accounting():
    result = run_uct(TinyTree(), "root", 2, simulations=8000, seed=17)
    assert result.simulations == 8000
    assert result.root_visits == 8000
    assert result.expanded_nodes >= 4
    assert sum(result.action_visits.values()) == 8000
    assert result.action == "risky"
    assert result.action_values["risky"] == pytest.approx(0.5, abs=0.035)
    assert result.action_values["safe"] == pytest.approx(0.4, abs=0.035)


def test_reproducibility():
    a = run_uct(TinyTree(), "root", 2, simulations=1000, seed=91)
    b = run_uct(TinyTree(), "root", 2, simulations=1000, seed=91)
    assert a == b


def test_invalid_transition_probability_rejected():
    class Bad(TinyTree):
        def transitions(self, s, a):
            if s == "root":
                return [(0.2, 0.0, "safe"), (0.2, 0.0, "risky_good")]
            return super().transitions(s, a)
    with pytest.raises(ValueError, match="sum to one"):
        run_uct(Bad(), "root", 2, simulations=10)


def test_invalid_configuration_rejected():
    with pytest.raises(ValueError):
        run_uct(TinyTree(), "root", 2, simulations=0)
    with pytest.raises(ValueError):
        exact_finite_horizon_value(TinyTree(), "root", -1)


class ContinuousGaussianBandit:
    """One-step finite-action MDP with continuous Gaussian rewards."""
    means = {"left": 0.2, "right": 0.7}
    stds = {"left": 0.4, "right": 0.8}

    def actions(self, state):
        return tuple(self.means) if state == "root" else ()

    def sample_transition(self, state, action, rng):
        assert state == "root"
        return float(rng.normal(self.means[action], self.stds[action])), "terminal"

    def terminal_value(self, state):
        return 0.0


def test_uct_accepts_continuous_gaussian_transition_sampler():
    result = run_uct(ContinuousGaussianBandit(), "root", 1,
                     simulations=12000, exploration=1.2, seed=71)
    assert result.action == "right"
    assert result.simulations == 12000
    assert set(result.action_values) == {"left", "right"}
    assert abs(result.action_values["left"] - 0.2) < 0.06
    assert abs(result.action_values["right"] - 0.7) < 0.08
