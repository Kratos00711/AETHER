import math
import pytest
from aether.envs import T1Config
from aether.oracles import T1ExactDP, solve_t1_bruteforce


@pytest.mark.parametrize("horizon", range(0, 6))
def test_top_down_exact_dp_matches_independent_bottom_up(horizon):
    cfg = T1Config(horizon=horizon)
    top = T1ExactDP(cfg).solve()
    bottom = solve_t1_bruteforce(cfg)
    assert top.value == pytest.approx(bottom.value, abs=1e-12)
    assert top.first_action == bottom.first_action
    assert top.reachable_states == bottom.reachable_states == math.comb(horizon + 9, 9)


def test_symmetric_root_tie_break_is_deterministic():
    solver = T1ExactDP(T1Config(horizon=4))
    q = solver.action_values()
    assert q[0] == pytest.approx(q[1], abs=1e-12)
    assert q[1] == pytest.approx(q[2], abs=1e-12)
    assert q[0] > 0.0
    assert solver.best_action() == 0


def test_posterior_state_changes_predictive_value_and_solver_accepts_counts():
    counts = (0, 4, 0, 0, 0, 0, 0, 0, 0)
    solver = T1ExactDP(T1Config(horizon=5))
    assert solver.action_values(counts, remaining=1)[0] == pytest.approx(-4/7)


def test_invalid_oracle_states_are_rejected():
    solver = T1ExactDP(T1Config(horizon=2))
    with pytest.raises(ValueError):
        solver.value((0, 1))
    with pytest.raises(ValueError):
        solver.value((-1,)*9)
    with pytest.raises(ValueError):
        solver.value((0,)*9, remaining=-1)


def test_nonfinite_prior_and_boolean_counts_are_rejected():
    with pytest.raises(ValueError):
        T1Config(prior=(1.0, float('nan'), 1.0))
    solver = T1ExactDP(T1Config(horizon=1))
    with pytest.raises(ValueError):
        solver.value((True,) + (0,)*8)


@pytest.mark.parametrize("horizon", [0, 1, 2])
def test_exact_dp_matches_exhaustive_contingent_policy_enumeration(horizon):
    from aether.oracles import solve_t1_exhaustive_policy
    cfg = T1Config(horizon=horizon, prior=(0.5, 1.25, 2.0),
                   payoff=((2.0, -1.0, 0.5), (0.0, 1.0, -2.0), (-1.5, 0.25, 1.0)))
    exact = T1ExactDP(cfg).solve()
    exhaustive = solve_t1_exhaustive_policy(cfg)
    assert exact.value == pytest.approx(exhaustive.value, abs=1e-12)
    assert exact.first_action == exhaustive.first_action


def test_exhaustive_policy_oracle_refuses_larger_horizons():
    from aether.oracles import solve_t1_exhaustive_policy
    with pytest.raises(ValueError):
        solve_t1_exhaustive_policy(T1Config(horizon=3))
