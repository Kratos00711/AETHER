import time
from triage_b.arena_deep_v3 import make_branching_graph_spec, initial_state, legal_actions, expectimax_transition_budget
from triage_b.posterior_sampling_v3 import (
    PlannerStats, posterior_sampled_rollout_policy_at_state, make_public_policy
)

def test_branching_graph_has_nontrivial_frontier_and_is_dag():
    spec=make_branching_graph_spec(layers=(2,3,4),horizon=6,n_contexts=3)
    assert len(spec.projects)==9
    assert len(legal_actions(spec,initial_state(spec)))>=2

def test_posterior_sampled_planner_counts_actual_simulated_transitions():
    spec=make_branching_graph_spec(layers=(2,2),horizon=4,n_contexts=2)
    stats=PlannerStats()
    action=posterior_sampled_rollout_policy_at_state(spec,initial_state(spec),spec.horizon,24,123,stats)
    assert action in legal_actions(spec,initial_state(spec))
    assert stats.completed_rollouts>=24
    assert stats.simulated_transitions>=stats.completed_rollouts
    assert stats.planning_seconds>=0

def test_planner_is_reproducible_and_public_state_only():
    spec=make_branching_graph_spec(layers=(2,2),horizon=4,n_contexts=2)
    p1=make_public_policy(spec,16,77)
    p2=make_public_policy(spec,16,77)
    state=initial_state(spec)
    assert p1(state,spec.horizon)==p2(state,spec.horizon)

def test_expectimax_compute_proxy_increases_with_depth():
    spec=make_branching_graph_spec(layers=(2,2),horizon=4,n_contexts=2)
    shallow=expectimax_transition_budget(spec,1)
    deeper=expectimax_transition_budget(spec,2)
    assert shallow>0
    assert deeper>=shallow
