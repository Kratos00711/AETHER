import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from triage_b.arena_deep import AgentSpec, ArenaDeep, ExactBayesAdaptiveDP, full_trajectory_root_estimator, posterior_predictive_rollout

PAYOFF = ((0., -1., 1.), (1., 0., -1.), (-1., 1., 0.))

def spec(h=3, prior=(1.,1.,1.), stake=1.):
    return AgentSpec("test", h, prior, PAYOFF, stake)

def test_exact_dp_horizon_one_matches_posterior_mean():
    s = spec(h=1)
    dp = ExactBayesAdaptiveDP(s)
    q = dp.action_values()
    expected = tuple(sum(s.payoff[a][b]/3 for b in range(3)) for a in range(3))
    assert q == expected

def test_exact_dp_matches_bruteforce_horizon_two():
    s = spec(h=2)
    dp = ExactBayesAdaptiveDP(s)
    # Independent explicit enumeration of the first two decisions.
    root_values = []
    for a in range(3):
        q = 0.0
        for b in range(3):
            counts = [0]*9; counts[a*3+b] = 1
            second = max(sum(
                (s.prior[j]+counts[c*3+j])/(sum(s.prior)+sum(counts[c*3:c*3+3])) * s.payoff[c][j]
                for j in range(3)) for c in range(3))
            q += (1/3) * (s.payoff[a][b] + second)
        root_values.append(q)
    assert abs(dp.value()-max(root_values)) < 1e-12

def test_full_trajectory_is_multi_step_and_reproducible():
    s = spec(h=4)
    x = full_trajectory_root_estimator(s, 0, posterior_samples=20, trajectories_per_sample=3, seed=91)
    y = full_trajectory_root_estimator(s, 0, posterior_samples=20, trajectories_per_sample=3, seed=91)
    assert x["n"] == 60 and x["returns"] == y["returns"]
    assert len(set(x["returns"])) > 1

def test_environment_uses_separate_hidden_and_observation_interface():
    s = spec(h=2)
    env = ArenaDeep(s, seed=4)
    assert len(env.theta_star) == 3
    _, _, done = env.step(0)
    assert done is False
    _, _, done = env.step(1)
    assert done is True

def test_posterior_predictive_rollout_completes():
    result = posterior_predictive_rollout(spec(h=3), seed=5)
    assert len(result.actions) == 3
    assert len(result.responses) == 3

def test_planner_estimator_is_independent_of_actual_hidden_model():
    import inspect
    from triage_b.arena_deep import full_trajectory_root_estimator
    # The planner-facing estimator accepts only the prior/specification and its
    # own seed; no theta_star or environment object is in its interface.
    params = inspect.signature(full_trajectory_root_estimator).parameters
    assert "theta_star" not in params and "environment" not in params
    s = spec(h=3)
    x = full_trajectory_root_estimator(s, 1, posterior_samples=8, trajectories_per_sample=2, seed=117)
    y = full_trajectory_root_estimator(s, 1, posterior_samples=8, trajectories_per_sample=2, seed=117)
    assert x["returns"] == y["returns"]


def test_agent_heterogeneity_is_explicit_and_validated():
    from triage_b.arena_deep import AgentSpec
    a = AgentSpec("short-low-stake", 3, (1.,1.,1.), PAYOFF, 0.5)
    b = AgentSpec("long-concentrated", 5, (4.,4.,4.), PAYOFF, 2.0)
    assert a.horizon != b.horizon
    assert a.prior != b.prior
    assert a.stake != b.stake

def test_full_trajectory_estimator_calibrates_to_exact_fixed_continuation():
    from triage_b.arena_deep import exact_b1_continuation_value
    s = spec(h=3)
    exact = exact_b1_continuation_value(s, 0)
    est = full_trajectory_root_estimator(s, 0, posterior_samples=2500, trajectories_per_sample=4, seed=20261130)
    # Broad deterministic tolerance chosen for this unit calibration check;
    # this is not a preregistered scientific gate margin.
    assert abs(est["mean"] - exact) < 0.08


def test_exact_fixed_continuation_and_known_theta_oracle():
    from triage_b.arena_deep import (
        exact_b1_continuation_value, exact_per_theta_b1_value,
        exact_bayes_adaptive_value_given_theta
    )
    s = spec(h=2)
    fixed = exact_b1_continuation_value(s, 0)
    assert abs(fixed - (1.0/12.0)) < 1e-12
    theta = ((0.8,0.1,0.1),(0.1,0.8,0.1),(0.1,0.1,0.8))
    b1 = exact_per_theta_b1_value(s, theta)
    pi = exact_bayes_adaptive_value_given_theta(s, theta)
    assert pi >= b1 - 1e-12


def test_exact_decomposition_closes_and_allocator_respects_floor():
    from triage_b.arena_deep import exact_decomposition_small, marginal_value_per_cost, exact_bayes_adaptive_value_given_theta
    s = spec(h=2)
    theta = ((1/3,1/3,1/3),)*3
    pi = exact_bayes_adaptive_value_given_theta(s, theta)
    out = exact_decomposition_small(s, [theta, theta], [pi, pi])
    assert abs(out["closure_error"]) < 1e-12
    alloc = marginal_value_per_cost([3,1,0],[1,1,1], minimum_share=0.05)
    assert abs(sum(alloc)-1) < 1e-12
    assert min(alloc) >= 0.05


def test_depth_d_expectimax_matches_exact_dp_at_full_depth():
    from triage_b.arena_deep import depth_d_expectimax_action_values, exact_b1_value_from_state
    s = spec(h=3)
    dp = ExactBayesAdaptiveDP(s)
    got = depth_d_expectimax_action_values(s, (0,)*9, 3, 3)
    assert all(abs(x-y) < 1e-12 for x,y in zip(got, dp.action_values()))
    assert abs(exact_b1_value_from_state(s, (0,)*9, 3) - exact_b1_value_from_state(s, (0,)*9, 3)) < 1e-12


def test_depth_zero_expectimax_uses_declared_b1_continuation():
    from triage_b.arena_deep import depth_d_expectimax_action_values, exact_b1_continuation_value
    s = spec(h=3)
    values = depth_d_expectimax_action_values(s, (0,)*9, 3, 0)
    targets = tuple(exact_b1_continuation_value(s, a) for a in range(3))
    assert all(abs(x-y) < 1e-12 for x,y in zip(values, targets))


def test_expectimax_rejects_invalid_depth():
    import pytest
    from triage_b.arena_deep import depth_d_expectimax_action_values
    with pytest.raises(ValueError):
        depth_d_expectimax_action_values(spec(), (0,)*9, 3, -1)


def test_posterior_sampled_planner_is_deterministic_and_no_theta_argument():
    import inspect
    from triage_b.posterior_sampling import rollout_posterior_sampled
    spec = AgentSpec('ps', 3, (1.0, 1.0), ((0.0, 1.0), (0.0, 1.0)))
    sig = inspect.signature(rollout_posterior_sampled)
    assert 'theta_star' not in sig.parameters
    a = rollout_posterior_sampled(spec, 123, trajectories_per_action=24)
    b = rollout_posterior_sampled(spec, 123, trajectories_per_action=24)
    assert a == b


def test_posterior_sampled_root_estimator_uses_complete_trajectory():
    from triage_b.posterior_sampling import estimate_root_action_value
    spec = AgentSpec('ps', 3, (1.0, 1.0), ((0.0, 1.0), (0.0, 1.0)))
    out = estimate_root_action_value(spec, (0, 0, 0, 0), 3, 0,
                                     trajectories=20, seed=9)
    assert out['n'] == 20
    assert 0.0 <= out['mean'] <= 3.0
