import pytest
from aether_v6.bmps_execution_preflight_v666 import (
    BMPSBOVariant, build_bmps_execution_preflight, proposed_cost_grid,
    shortlist_budget_scenarios,
)
from aether_v6.bmps_protocol import run_bmps_multi_paper_protocol


def test_cost_grid_is_explicit_candidate_not_paper_exact():
    costs = proposed_cost_grid()
    assert len(costs) == 7
    assert costs[0] == pytest.approx(1e-4)
    assert costs[-1] == pytest.approx(1e-1)
    pre = build_bmps_execution_preflight()
    assert pre["proposed_costs"]["status"] == "candidate_grid_not_source_exact"
    assert pre["execution_authorized"] is False


def test_shortlist_ambiguity_is_bracketed_without_resolving_source():
    s = shortlist_budget_scenarios()
    assert s["source_interpretation"] == "ambiguous_per_candidate_vs_pooled_total"
    assert s["variants"]["per_candidate"]["candidate_episode_evaluations_total"] == 25000
    assert s["variants"]["pooled_total_equal_allocation"]["candidate_episode_evaluations_total"] == 5000
    pre = build_bmps_execution_preflight()
    rows = pre["selected_scenarios"]
    assert rows["per_candidate"]["total_episodes_over_grid"] == 1_036_000
    assert rows["pooled_total_equal_allocation"]["total_episodes_over_grid"] == 476_000


def test_bo_variant_is_explicit_and_validated():
    assert BMPSBOVariant().validate().candidate_pool_size == 512
    seed_policy = BMPSBOVariant().validate().seed_policy
    assert "manifest_mode" in seed_policy
    assert "transactionally registered uint32 handoffs" in seed_policy
    assert "legacy_mode" in seed_policy
    assert "root_seed_plus_iteration" in seed_policy
    with pytest.raises(ValueError):
        BMPSBOVariant(ei_xi=-1).validate()
    with pytest.raises(ValueError):
        BMPSBOVariant(candidate_pool_size=0).validate()


def test_protocol_pooled_total_allocates_equal_selection_budget(monkeypatch):
    def fake_episode(seed, weights, **kwargs):
        return (float(weights[0]), 0, 0)
    monkeypatch.setattr("aether_v6.bmps_protocol.run_bmps_multi_episode", fake_episode)
    result = run_bmps_multi_paper_protocol(
        arms=2, cost=.01, legacy_rng_mode="historical_compatibility", seed=9, horizon=4, bo_iterations=4, train_episodes=2,
        selection_top_k=2, selection_episodes=10, test_episodes=3, mc_samples=8,
        initial_random=2, selection_budget_mode="pooled_total")
    assert result["budgets"]["selection_episodes_per_candidate"] == 5
    assert result["budgets"]["selection_candidate_episode_evaluations_total"] == 10
    assert result["budgets"]["selection_budget_interpretation"] == "declared_pooled_total_equal_allocation_variant"
    assert result["partition_audit"]["test_seed_manifest_sha256"]


def test_protocol_per_candidate_mode_preserves_legacy_budget(monkeypatch):
    monkeypatch.setattr("aether_v6.bmps_protocol.run_bmps_multi_episode", lambda *a, **k: (0.1, 0, 0))
    result = run_bmps_multi_paper_protocol(
        arms=2, cost=.01, legacy_rng_mode="historical_compatibility", seed=9, horizon=4, bo_iterations=2, train_episodes=1,
        selection_top_k=2, selection_episodes=7, test_episodes=2, mc_samples=8,
        initial_random=2, selection_budget_mode="per_candidate")
    assert result["budgets"]["selection_episodes_per_candidate"] == 7
    assert result["budgets"]["selection_candidate_episode_evaluations_total"] == 14


def test_pooled_total_requires_equal_divisible_allocation(monkeypatch):
    with pytest.raises(ValueError, match="divisible"):
        run_bmps_multi_paper_protocol(
            arms=2, cost=.01, legacy_rng_mode="historical_compatibility", seed=9, horizon=4, bo_iterations=2, train_episodes=1,
            selection_top_k=2, selection_episodes=7, test_episodes=2, mc_samples=8,
            initial_random=2, selection_budget_mode="pooled_total")
