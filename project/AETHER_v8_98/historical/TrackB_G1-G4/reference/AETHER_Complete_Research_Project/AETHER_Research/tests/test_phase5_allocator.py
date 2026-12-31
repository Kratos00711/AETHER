import numpy as np
import pytest

from triage.envs.arena_n import ArenaN, legal_boss_actions
from triage.models.dirichlet_model import DirichletOpponentModel
from triage.planners.allocator import (
    ALLOCATION_BASELINES, AgentRequest, allocate_baseline, allocate_global,
)


def _requests(n=4):
    return [
        AgentRequest(
            i, DirichletOpponentModel(), (0, 1, 2, 3, 4, 5),
            urgency=float(i), deadline=10 + i, cached_action=0, tick=0,
        )
        for i in range(n)
    ]


def test_global_allocator_never_exceeds_shared_tick_budget():
    result = allocate_global(_requests(5), 37, batch_size=4, seed=11,
                             n_models=32, mc_samples=16)
    assert result.spent <= result.tick_budget
    assert result.spent + result.unused == result.tick_budget
    assert all(a.simulations == a.batches * 4 for a in result.allocations)
    assert all(a.action in range(6) for a in result.allocations)


def test_minimum_batches_are_served_by_urgency_then_deadline():
    requests = [
        AgentRequest(0, DirichletOpponentModel(), (0, 1, 2, 3, 4, 5),
                     urgency=0, deadline=1, cached_action=5),
        AgentRequest(1, DirichletOpponentModel(), (0, 1, 2, 3, 4, 5),
                     urgency=5, deadline=9, cached_action=4),
        AgentRequest(2, DirichletOpponentModel(), (0, 1, 2, 3, 4, 5),
                     urgency=5, deadline=3, cached_action=3),
    ]
    result = allocate_global(requests, 4, batch_size=4, seed=2,
                             n_models=16, mc_samples=16)
    by_id = {a.agent_id: a for a in result.allocations}
    assert by_id[2].batches == 1  # same urgency, earlier deadline
    assert by_id[1].batches == 0
    assert by_id[0].batches == 0
    assert by_id[1].deadline_miss and by_id[0].deadline_miss
    assert by_id[1].fallback == "cached_plan"
    assert by_id[0].action == 5


def test_global_allocator_is_deterministic_for_fixed_seed():
    a = allocate_global(_requests(4), 32, batch_size=4, seed=19,
                        n_models=32, mc_samples=16)
    b = allocate_global(_requests(4), 32, batch_size=4, seed=19,
                        n_models=32, mc_samples=16)
    assert a == b


@pytest.mark.parametrize("strategy", ALLOCATION_BASELINES)
def test_each_allocation_baseline_respects_budget_and_returns_all_agents(strategy):
    result = allocate_baseline(_requests(4), 32, strategy=strategy,
                               batch_size=4, seed=5, n_models=32, mc_samples=16)
    assert result.spent <= 32
    assert result.spent + result.unused == 32
    assert {a.agent_id for a in result.allocations} == {0, 1, 2, 3}
    assert all(a.action in range(6) for a in result.allocations)


def test_baselines_use_equal_simulation_budget_when_divisible():
    for strategy in ALLOCATION_BASELINES:
        result = allocate_baseline(_requests(4), 32, strategy=strategy,
                                   batch_size=4, seed=5, n_models=32, mc_samples=16)
        assert result.spent == 32


def test_allocator_integrates_with_asynchronous_arena_n_and_logs_fallbacks():
    arena = ArenaN(["aggressive", "defensive", "evasive"], seed=8, deadline_budget=3)
    requests = [
        AgentRequest(i, arena.models[i], legal_boss_actions(arena.duels[i].state),
                     urgency=float(i), deadline=1, cached_action=arena.cached_actions[i])
        for i in arena.ready_agents()
    ]
    result = allocate_global(requests, 8, batch_size=4, seed=22,
                             n_models=16, mc_samples=16)
    decisions = {a.agent_id: a.action for a in result.allocations}
    events = arena.tick(decisions, served_limit=3)
    assert len(events) == 3
    assert all(e.reward == pytest.approx(float(e.reward)) for e in events)
    assert len(result.allocations) == 3
    assert result.deadline_misses >= 1


def test_allocator_rejects_duplicate_ids_and_invalid_budget():
    reqs = _requests(2)
    with pytest.raises(ValueError):
        allocate_global([reqs[0], reqs[0]], 10, batch_size=2)
    with pytest.raises(ValueError):
        allocate_global(reqs, -1, batch_size=2)


def test_p5_baseline_methods_are_not_all_the_same_distribution():
    reqs = _requests(4)
    # With non-divisible batch units, round-robin's seeded cursor rotates the
    # remainder while equal split uses the stable priority order.
    equal = allocate_baseline(reqs, 20, strategy="equal_split", batch_size=4, seed=0)
    rr = allocate_baseline(reqs, 20, strategy="round_robin", batch_size=4, seed=2)
    assert [a.batches for a in equal.allocations] != [a.batches for a in rr.allocations]


def test_p5_experiment_runner_smoke(tmp_path):
    import yaml
    from triage.experiments.run_phase5_allocator_validation import run

    config = {
        "version": 1,
        "experiment": "P5_test_smoke",
        "seed_role": "development_only",
        "agent_counts": [4],
        "n_seeds": 1,
        "ticks": 1,
        "seed_base": 123,
        "batch_size": 4,
        "tick_budget_per_agent": 8,
        "posterior_models": 16,
        "kg_mc_samples": 16,
        "mode": "budget_constrained",
        "lambda_c": 0.0,
        "policy_library": ["aggressive", "defensive", "evasive", "mixed_stochastic"],
    }
    config_path = tmp_path / "p5.yaml"
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    result = run(str(config_path))
    assert result["project"] == "AETHER"
    assert result["framework"] == "TRIAGE"
    assert result["seed_role"] == "development_only"
    assert result["metadata"]["config_sha256"]
    assert result["metadata"]["scenario_seeds"]
    assert len(result["records"]) == 5
    assert result["decision_log"]
    first_log = result["decision_log"][0]
    assert {"agent_id", "tick", "q_estimates", "evpi", "raw_evpi", "crr_status",
            "think_index", "chosen_action", "executed_action", "route_reason",
            "deadline_status"} <= set(first_log)
    assert set(result["summaries_by_N"]["4"]) == {
        "global_think_heap", "equal_split", "entropy_proportional",
        "per_agent_adaptive_equal_share", "round_robin",
    }
    assert all(r["total_simulations"] <= 32 for r in result["records"])


def test_budget_constrained_global_allocator_spends_every_full_batch():
    result = allocate_global(_requests(7), 56, batch_size=4, seed=91,
                             mode="budget_constrained", n_models=16, mc_samples=16)
    assert result.spent == 56
    assert result.unused == 0
    assert result.spent == sum(a.simulations for a in result.allocations)


def test_p5_equal_wallclock_runner_smoke(tmp_path):
    import yaml
    from triage.experiments.run_phase5_equal_wallclock import run

    config = {
        "version": 1,
        "experiment": "P5_wallclock_test",
        "seed_role": "development_only",
        "agent_counts": [4],
        "n_seeds": 1,
        "seed_base": 123,
        "batch_size": 4,
        "tick_budget_per_agent": 8,
        "posterior_models": 16,
        "kg_mc_samples": 16,
        "mode": "budget_constrained",
        "lambda_c": 0.0,
        "equal_wallclock_seconds": 0.02,
        "policy_library": ["aggressive", "defensive", "evasive", "mixed_stochastic"],
    }
    config_path = tmp_path / "p5_wallclock.yaml"
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    result = run(str(config_path))
    assert result["seed_role"] == "development_only"
    assert result["metadata"]["test_seeds_used"] is False
    assert len(result["records"]) == 2
    assert {r["method"] for r in result["records"]} == {"global_think_heap", "equal_split"}
    assert all(r["total_simulations"] == r["decision_epochs_completed"] * 32
               for r in result["records"])


def test_global_allocator_refreshes_crr_as_rollouts_accumulate(monkeypatch):
    import triage.planners.allocator as allocator_module

    observed = []
    original = allocator_module._refresh_decomposition

    def recording_refresh(work, *, seed, n_models):
        observed.append((work.request.agent_id, work.simulations))
        return original(work, seed=seed, n_models=n_models)

    monkeypatch.setattr(allocator_module, "_refresh_decomposition", recording_refresh)
    result = allocate_global(_requests(3), 24, batch_size=4, seed=77,
                             n_models=16, mc_samples=16)
    assert result.spent == 24
    for agent_id in range(3):
        rollout_counts = [count for who, count in observed if who == agent_id]
        assert 0 in rollout_counts
        assert 4 in rollout_counts
        assert all(b > a for a, b in zip(rollout_counts, rollout_counts[1:]))


def test_p5_seedsequence_hierarchy_is_stable_and_disjoint_across_regimes():
    from triage.experiments.run_phase5_allocator_validation import (
        _scenario_sequence, _seed_value,
    )

    regimes = (4, 16, 64, 256)
    values = [
        _seed_value(_scenario_sequence(510000, regimes, n, i))
        for n in regimes for i in range(117)
    ]
    assert len(values) == len(set(values)) == 468
    first = _seed_value(_scenario_sequence(510000, regimes, 64, 7))
    second = _seed_value(_scenario_sequence(510000, regimes, 64, 7))
    assert first == second


def test_arena_n_accepts_explicit_spawned_agent_seeds():
    seeds = [101, 202, 303]
    first = ArenaN(["aggressive", "defensive", "evasive"], agent_seeds=seeds)
    second = ArenaN(["aggressive", "defensive", "evasive"], agent_seeds=seeds)
    assert [d.shift_at for d in first.duels] == [d.shift_at for d in second.duels]
    assert [d._rng.random() for d in first.duels] == [d._rng.random() for d in second.duels]


def test_cost_penalised_global_allocator_keeps_lambda_stopping_rule():
    result = allocate_global(_requests(4), 32, batch_size=4, seed=81,
                             mode="cost_penalised", lambda_c=1e9,
                             n_models=16, mc_samples=16)
    assert result.spent == 16  # mandatory minimum batch per agent only
    assert result.unused == 16


def test_global_and_local_allocator_expose_exact_small_batch_kg_path():
    reqs = [
        AgentRequest(i, DirichletOpponentModel(), (0, 1, 2, 3, 4, 5))
        for i in range(2)
    ]
    global_result = allocate_global(
        reqs, 8, batch_size=2, seed=17, n_models=16,
        mc_samples=16, kg_estimator="exact",
    )
    local_result = allocate_baseline(
        reqs, 8, strategy="per_agent_adaptive_equal_share", batch_size=2,
        seed=17, n_models=16, mc_samples=16, kg_estimator="exact",
    )
    assert global_result.spent <= 8
    assert local_result.spent <= 8
    assert all(a.action in range(6) for a in global_result.allocations)
    assert all(a.action in range(6) for a in local_result.allocations)


def test_allocator_rejects_exact_kg_for_batch_above_supported_limit():
    with pytest.raises(ValueError):
        allocate_global(_requests(2), 16, batch_size=8, kg_estimator="exact")


def test_equal_priority_minimum_service_uses_wait_age_before_agent_id():
    from triage.models.dirichlet_model import DirichletOpponentModel
    from triage.planners.allocator import AgentRequest, allocate_global

    requests = [
        AgentRequest(i, DirichletOpponentModel(), tuple(range(6)), cached_action=i,
                     service_age=age)
        for i, age in ((0, 0), (1, 5), (2, 2))
    ]
    result = allocate_global(requests, tick_budget=4, batch_size=4, seed=9,
                             n_models=16, mc_samples=16)
    by_id = {item.agent_id: item for item in result.allocations}
    assert by_id[1].batches == 1
    assert by_id[0].deadline_miss and by_id[2].deadline_miss


def test_arena_n_tracks_last_successful_service_tick():
    from triage.envs.arena_n import ArenaN, legal_boss_actions

    arena = ArenaN(["aggressive", "defensive"], seed=9, deadline_budget=1)
    first = arena.ready_agents()[0]
    action = legal_boss_actions(arena.duels[first].state)[0]
    arena.tick({first: action}, served_limit=1)
    assert arena.last_served_tick[first] == 0
    assert arena.last_served_tick[1] == -1


def test_allocation_result_exposes_service_order_for_environment_scheduler():
    requests = [
        AgentRequest(0, DirichletOpponentModel(), tuple(range(6)), cached_action=0, service_age=0),
        AgentRequest(1, DirichletOpponentModel(), tuple(range(6)), cached_action=1, service_age=5),
        AgentRequest(2, DirichletOpponentModel(), tuple(range(6)), cached_action=2, service_age=2),
    ]
    result = allocate_global(requests, tick_budget=4, batch_size=4, seed=10,
                              n_models=16, mc_samples=16)
    assert result.service_order == (1, 2, 0)
