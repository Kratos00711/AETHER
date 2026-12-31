import pytest
from aether_v6.bmps_protocol import run_bmps_multi_paper_protocol


def _run(mode):
    calls = []
    def fake_episode(seed, weights, **kwargs):
        calls.append((int(seed), tuple(weights)))
        return (float(weights[0] + (seed % 11) / 1000.0), 0, 0)
    out = run_bmps_multi_paper_protocol(
        arms=2, cost=0.01, legacy_rng_mode="historical_compatibility", seed=932, horizon=4,
        bo_iterations=5, train_episodes=2, selection_top_k=5,
        selection_episodes=10 if mode == "pooled_total" else 10,
        test_episodes=3, mc_samples=2, initial_random=5,
        ei_candidate_pool=8, selection_budget_mode=mode,
        episode_runner=fake_episode,
    )
    return out, calls


def test_per_candidate_5000_variant_accounting_and_common_random_numbers():
    out, calls = _run("per_candidate")
    assert out["budgets"]["selection_episodes_per_candidate"] == 10
    assert out["budgets"]["selection_candidate_episode_evaluations_total"] == 50
    assert [r["selection"]["n"] for r in out["selection"]] == [10] * 5
    assert out["partition_audit"]["candidate_selection_uses_common_random_numbers"] is True
    assert len(calls) == 5 * 2 + 5 * 10 + 3


def test_pooled_total_5000_variant_evenly_allocates_and_accounts():
    out, calls = _run("pooled_total")
    assert out["budgets"]["selection_episodes_per_candidate"] == 2
    assert out["budgets"]["selection_candidate_episode_evaluations_total"] == 10
    assert [r["selection"]["n"] for r in out["selection"]] == [2] * 5
    assert out["partition_audit"]["candidate_selection_uses_common_random_numbers"] is True
    assert len(calls) == 5 * 2 + 5 * 2 + 3


def test_pooled_total_rejects_nondivisible_budget():
    with pytest.raises(ValueError, match="divisible"):
        run_bmps_multi_paper_protocol(
            arms=2, cost=.01, legacy_rng_mode="historical_compatibility", seed=1, horizon=4, bo_iterations=5,
            train_episodes=1, selection_top_k=5, selection_episodes=11,
            test_episodes=1, mc_samples=1, initial_random=5,
            selection_budget_mode="pooled_total", episode_runner=lambda *a, **k: (0.,0,0),
        )
