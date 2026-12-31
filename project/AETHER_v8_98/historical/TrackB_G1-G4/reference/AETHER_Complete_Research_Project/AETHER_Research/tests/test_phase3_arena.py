import numpy as np
import pytest

from triage.envs.arena_n import (
    ArenaDuel, ArenaN, ArenaState, PAYOFF, POLICY_NAMES, legal_boss_actions,
    player_policy_distribution,
)
from triage.experiments.run_phase3_arena_validation import run as run_p3
from triage.planners.baselines import (
    b0_uniform_opponent, b1_greedy_posterior, b2_exact_expectimax,
    b3_fixed_budget_monte_carlo, b4_sequential_halving, b5_kg_only,
    b6_entropy_threshold, b7_lucb_stop,
)
from triage.models.dirichlet_model import DirichletOpponentModel


def test_payoff_matrix_has_no_componentwise_dominant_action():
    p = np.asarray(PAYOFF)
    for i in range(6):
        for j in range(6):
            if i != j:
                assert not (np.all(p[i] >= p[j]) and np.any(p[i] > p[j]))


def test_policy_probabilities_and_reactive_dependence():
    state = ArenaState()
    for policy in POLICY_NAMES:
        for a in range(6):
            p = player_policy_distribution(policy, state, a)
            assert len(p) == 5
            assert all(0 <= x <= 1 for x in p)
            assert sum(p) == pytest.approx(1.0)
    assert player_policy_distribution("reactive_counter", state, 0) != \
           player_policy_distribution("reactive_counter", state, 5)


def test_prediction_relevance_all_library_policies():
    result = run_p3()
    assert result["all_policy_margins_positive"]
    assert result["minimum_prediction_value_margin"] > 0


def test_arena_state_bounds_and_legal_action():
    duel = ArenaDuel("aggressive", seed=7)
    for _ in range(10):
        legal = legal_boss_actions(duel.state)
        if not legal:
            break
        result = duel.step(legal[0])
        assert 0 <= result.state.boss_hp <= 10
        assert 0 <= result.state.player_hp <= 10
        assert result.state.distance in (0,1,2)


def test_arena_n_deadline_fallback_logged_and_model_updated():
    arena = ArenaN(["aggressive", "defensive"], seed=2, deadline_budget=1)
    ready = arena.ready_agents()
    events = arena.tick({ready[0]: 0}, served_limit=1)
    assert len(events) == 2
    assert sum(e.deadline_miss for e in events) == 1
    assert any(e.fallback in ("greedy", "cached_plan") for e in events if e.deadline_miss)
    assert arena.models[ready[0]].counts.sum() == 1


def test_baselines_reproducible_and_legal():
    model = DirichletOpponentModel()
    for a, b in [(0,0),(0,1),(1,2),(2,3),(3,4)]:
        model.update(a,b)
    legal = (0,2,3,5)
    outputs = [
        b0_uniform_opponent(80, 3, legal, seed=9),
        b1_greedy_posterior(model, legal),
        b2_exact_expectimax(model, legal, depth=2),
        b3_fixed_budget_monte_carlo(model, 80, legal, seed=9),
        b4_sequential_halving(model, 80, legal, seed=9),
        b5_kg_only(model, legal, seed=9, max_samples=80),
        b6_entropy_threshold(model, legal, max_samples=80, seed=9),
        b7_lucb_stop(model, legal, max_samples=80, seed=9),
    ]
    assert all(x.action in legal for x in outputs)
    assert outputs[3].simulations == 80
    assert outputs[4].simulations == 80
    assert outputs[6].simulations == 80
    b3a = b3_fixed_budget_monte_carlo(model, 80, legal, seed=9)
    b3b = b3_fixed_budget_monte_carlo(model, 80, legal, seed=9)
    assert b3a.action == b3b.action
    np.testing.assert_allclose(b3a.q_estimates, b3b.q_estimates, equal_nan=True)


def test_b2_exact_expectimax_is_deterministic_and_does_not_mutate_belief():
    model = DirichletOpponentModel()
    model.update(0, 1)
    before = model.counts.copy()
    a = b2_exact_expectimax(model, depth=2, state=ArenaState())
    b = b2_exact_expectimax(model, depth=2, state=ArenaState())
    assert a == b
    assert a.action in legal_boss_actions(ArenaState())
    np.testing.assert_array_equal(model.counts, before)


def test_strategy_shift_time_is_seeded_and_reproducible():
    a = ArenaDuel("shift_aggressive_to_evasive", seed=123)
    b = ArenaDuel("shift_aggressive_to_evasive", seed=123)
    c = ArenaDuel("shift_aggressive_to_evasive", seed=124)
    assert a.shift_at == b.shift_at
    assert 3 <= a.shift_at <= 8
    assert c.shift_at != a.shift_at or c.shift_at in range(3, 9)


def test_arena_n_decisions_are_asynchronous_by_action_duration():
    arena = ArenaN(["aggressive", "defensive"], seed=10, deadline_budget=2)
    events = arena.tick({0: 1, 1: 0}, served_limit=2)
    assert len(events) == 2
    assert arena.tick_index == 1
    assert arena.next_ready[0] == 2
    assert arena.next_ready[1] == 1
    assert arena.ready_agents() == (1,)


def test_arena_n_honors_allocator_selected_agent_not_just_lowest_id():
    arena = ArenaN(["aggressive", "defensive"], seed=14, deadline_budget=1)
    events = arena.tick({1: 0})
    by_id = {e.agent_id: e for e in events}
    assert by_id[1].served is True
    assert by_id[0].deadline_miss is True
