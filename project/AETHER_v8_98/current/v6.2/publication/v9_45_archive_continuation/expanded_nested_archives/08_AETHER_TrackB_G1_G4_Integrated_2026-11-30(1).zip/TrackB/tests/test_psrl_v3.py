import math
from triage_b.arena_deep_v3 import make_branching_graph_spec, initial_state, legal_actions, simulate_episode
from triage_b.posterior_sampling_v3 import posterior_sampled_finite_horizon_policy, PSRLStats


def test_psrl_returns_legal_public_action_and_counts_work():
    spec = make_branching_graph_spec(layers=(2, 2), horizon=3, n_contexts=2)
    stats = PSRLStats()
    policy = posterior_sampled_finite_horizon_policy(spec, seed=17, stats=stats)
    action = policy(initial_state(spec), spec.horizon)
    assert action in legal_actions(spec, initial_state(spec))
    assert stats.posterior_draws == 1
    assert stats.expanded_state_actions > 0
    assert stats.model_transitions == 2 * stats.expanded_state_actions
    assert stats.planning_seconds >= 0


def test_psrl_is_deterministic_for_same_public_state_and_seed():
    spec = make_branching_graph_spec(layers=(2, 2), horizon=3, n_contexts=2)
    s = initial_state(spec)
    a = posterior_sampled_finite_horizon_policy(spec, seed=123)(s, spec.horizon)
    b = posterior_sampled_finite_horizon_policy(spec, seed=123)(s, spec.horizon)
    assert a == b


def test_psrl_policy_executes_without_true_theta_argument():
    spec = make_branching_graph_spec(layers=(2, 2), horizon=3, n_contexts=2)
    policy = posterior_sampled_finite_horizon_policy(spec, seed=5)
    value = simulate_episode(spec, theta_star=(0.3, 0.7), policy_fn=policy, seed=9)
    assert math.isfinite(value)
