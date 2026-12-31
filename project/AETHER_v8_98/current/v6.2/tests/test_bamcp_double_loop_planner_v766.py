import pytest
from aether_v6.bamcp_double_loop_planner_v766 import DoubleLoopBAMCPPlanner
from aether_v6.bamcp_double_loop_v764 import true_step


def test_planner_is_seed_deterministic_and_returns_valid_action():
    p1 = DoubleLoopBAMCPPlanner(rollout_learning_rate=.1)
    p2 = DoubleLoopBAMCPPlanner(rollout_learning_rate=.1)
    a1, d1 = p1.plan(0, simulations=80, seed=17, max_depth=18)
    a2, d2 = p2.plan(0, simulations=80, seed=17, max_depth=18)
    assert a1 in (0, 1)
    assert a1 == a2
    assert d1["root_visits"] == d2["root_visits"] == 80
    assert d1["root_action_mean_returns"] == d2["root_action_mean_returns"]
    assert d1["lazy_transition_rows_sampled_total"] >= 80


def test_planner_uses_prior_counts_after_real_observations_and_updates_rollout_q():
    planner = DoubleLoopBAMCPPlanner(rollout_learning_rate=.5)
    nxt, reward = true_step(4, 0)
    planner.observe_real_transition(4, 0, nxt, reward)
    assert planner.real_steps == 1
    assert planner.transition_counts[4][0][0] == 1
    assert planner.rollout_q[4][0] == .5
    _, diagnostics = planner.plan(4, simulations=20, seed=4, max_depth=8)
    assert diagnostics["real_observations_in_posterior"] == 1


def test_planner_does_not_accept_simulation_updates_as_real_observations():
    planner = DoubleLoopBAMCPPlanner(rollout_learning_rate=.2)
    planner.plan(0, simulations=30, seed=1, max_depth=8)
    assert planner.real_steps == 0
    assert sum(sum(sum(row) for row in state) for state in planner.transition_counts) == 0


def test_real_observation_rejects_reward_mismatch():
    planner = DoubleLoopBAMCPPlanner(rollout_learning_rate=.2)
    with pytest.raises(ValueError):
        planner.observe_real_transition(4, 0, 0, 99.0)


def test_source_parameters_can_be_selected_without_hiding_unknown_learning_rate():
    planner = DoubleLoopBAMCPPlanner(rollout_learning_rate=.1, gamma=.95,
        rollout_epsilon=.5, exploration_constant=3.0)
    assert planner.gamma == .95
    assert planner.rollout_epsilon == .5
    assert planner.exploration_constant == 3.0
    assert planner.rollout_learning_rate == .1


def test_invalid_rollout_learning_rate_is_rejected():
    with pytest.raises(ValueError):
        DoubleLoopBAMCPPlanner(rollout_learning_rate=0)
