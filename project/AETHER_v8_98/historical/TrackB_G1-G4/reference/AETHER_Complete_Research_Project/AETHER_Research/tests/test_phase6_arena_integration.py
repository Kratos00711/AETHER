from __future__ import annotations

import numpy as np
import pytest

from triage.models.dirichlet_model import DirichletOpponentModel
from triage.planners import AgentRequest, allocate_global, probe_arena_n


def test_arena_probe_uses_native_six_by_five_posterior_and_is_deterministic():
    model = DirichletOpponentModel()
    first = probe_arena_n(model, legal_actions=(0, 1, 2, 3, 4, 5),
                          remaining_reuse_decisions=5, n_models=256, seed=31)
    second = probe_arena_n(model, legal_actions=(0, 1, 2, 3, 4, 5),
                           remaining_reuse_decisions=5, n_models=256, seed=31)
    assert first == second
    assert first.route in ("ACT", "PROBE")
    assert first.action in range(6)
    assert len(first.probe_values) == 6
    assert all(len(item.ess_by_response) == 5 for item in first.probe_values)


def test_arena_probe_acts_when_no_future_reuse_is_possible():
    model = DirichletOpponentModel()
    result = probe_arena_n(model, remaining_reuse_decisions=0, n_models=128, seed=4)
    assert result.route == "ACT"
    assert all(item.h_eff == 0 for item in result.probe_values)


def test_arena_probe_validates_context_frequency_shape():
    with pytest.raises(ValueError):
        probe_arena_n(DirichletOpponentModel(), remaining_reuse_decisions=3,
                      context_frequencies=(1/3, 1/3, 1/3), n_models=128)


def test_global_allocator_can_route_think_then_probe_without_changing_budget():
    requests = [AgentRequest(i, DirichletOpponentModel(), tuple(range(6))) for i in range(2)]
    result = allocate_global(
        requests, 32, batch_size=8, seed=55, n_models=64, mc_samples=32,
        probe_enabled=True, probe_remaining_reuse_decisions=4,
        probe_n_models=128,
    )
    assert result.spent <= result.tick_budget
    assert len(result.allocations) == 2
    assert all(item.route in ("ACT", "PROBE") for item in result.allocations)
    assert all(item.probe_value is not None for item in result.allocations)
    assert all(item.probe_min_ess is not None for item in result.allocations)
    assert all(item.probe_posterior_model_draws >= 128 for item in result.allocations)
    assert all(item.probe_fallback_resamples >= 0 for item in result.allocations)


def test_bamcp_rollout_sensitivity_options_are_deterministic_and_validated():
    from aether.envs.t1_repeated_game import T1Config
    from triage.planners import bamcp_action

    cfg = T1Config(horizon=4)
    a = bamcp_action(cfg, remaining_decisions=4, simulations=64, seed=88,
                     rollout_policy="epsilon_greedy", rollout_epsilon=0.2)
    b = bamcp_action(cfg, remaining_decisions=4, simulations=64, seed=88,
                     rollout_policy="epsilon_greedy", rollout_epsilon=0.2)
    assert a == b
    with pytest.raises(ValueError):
        bamcp_action(cfg, remaining_decisions=4, simulations=64,
                     rollout_policy="bad")


def test_end_to_end_arena_tick_accepts_think_probe_act_allocation():
    from triage.envs.arena_n import ArenaN, legal_boss_actions

    arena = ArenaN(["aggressive", "defensive"], seed=91, deadline_budget=2)
    requests = [
        AgentRequest(i, arena.models[i], legal_boss_actions(arena.duels[i].state),
                     cached_action=arena.cached_actions[i])
        for i in arena.ready_agents()
    ]
    allocation = allocate_global(
        requests, 16, batch_size=4, seed=92, n_models=16, mc_samples=16,
        probe_enabled=True, probe_remaining_reuse_decisions=3, probe_n_models=64,
    )
    decisions = {item.agent_id: item.action for item in allocation.allocations}
    events = arena.tick(decisions, served_limit=2)
    assert len(events) == 2
    assert all(event.action in range(6) for event in events)
    assert all(item.route in ("ACT", "PROBE") for item in allocation.allocations)


def test_deadline_fallback_is_not_overridden_by_probe():
    request = AgentRequest(0, DirichletOpponentModel(), tuple(range(6)), cached_action=4)
    result = allocate_global(
        [request], 0, batch_size=4, seed=7, probe_enabled=True,
        probe_remaining_reuse_decisions=5, probe_n_models=64,
    )
    allocation = result.allocations[0]
    assert allocation.deadline_miss
    assert allocation.action == 4
    assert allocation.route == "ACT"
    assert allocation.probe_posterior_model_draws is None


def test_bamcp_one_step_converges_to_independent_exact_dp_action_on_separated_prior():
    from aether.envs.t1_repeated_game import T1Config
    from aether.oracles.t1_dp import T1ExactDP
    from triage.planners import bamcp_action

    cfg = T1Config(horizon=1, prior=(100.0, 1.0, 1.0))
    exact_action = T1ExactDP(cfg).solve().first_action
    result = bamcp_action(cfg, remaining_decisions=1, simulations=4096, seed=77,
                          root_recommendation="max_mean")
    assert result.action == exact_action == 1
    assert sum(result.root_visits) == 4096


def test_arena_probe_model_draw_accounting_counts_all_six_contexts_and_fallbacks():
    from triage.models.dirichlet_model import DirichletOpponentModel
    from triage.planners.arena_probe import probe_arena_n

    model = DirichletOpponentModel(prior=(0.01, 0.01, 0.01, 0.01, 0.01))
    result = probe_arena_n(model, remaining_reuse_decisions=6, n_models=128, seed=123)
    assert result.fallback_resamples > 0
    assert result.posterior_model_draws == 6 * 128 * (1 + result.fallback_resamples)


def test_agent_request_accepts_valid_policy_specific_probe_context_frequencies():
    import pytest
    from triage.models.dirichlet_model import DirichletOpponentModel

    frequencies = (0.1, 0.2, 0.1, 0.2, 0.2, 0.2)
    request = AgentRequest(0, DirichletOpponentModel(), tuple(range(6)),
                           probe_context_frequencies=frequencies)
    assert request.probe_context_frequencies == frequencies
    with pytest.raises(ValueError):
        AgentRequest(1, DirichletOpponentModel(), tuple(range(6)),
                     probe_context_frequencies=(1.0, 1.0, 1.0, 1.0, 1.0, 1.0))
