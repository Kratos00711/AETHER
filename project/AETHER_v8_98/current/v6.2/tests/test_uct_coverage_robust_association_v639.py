import json
from pathlib import Path


def _load():
    path = Path(__file__).resolve().parents[1] / "results/dev/uct_coverage_robust_association_audit_v6_39.json"
    return json.loads(path.read_text())


def test_v639_uses_worlds_as_independent_units():
    data = _load()
    assert len(data["association_results"]) == 12
    assert all(row["worlds"] == 48 for row in data["association_results"])


def test_policy_map_coverage_and_search_coverage_are_distinguished():
    data = _load()
    assert len(data["coverage_results"]) == 12
    assert all(row["mean_map_coverage_fraction"] == 1.0 for row in data["coverage_results"])
    # Actual UCT visits are separate from fallback-inclusive serialized maps.
    assert any(row["mean_actual_search_state_coverage"] < 1.0
               for row in data["association_results"])
    assert all(row["mean_fallback_fraction"] >= 0.0
               for row in data["association_results"])


def test_robust_association_statistics_are_present():
    data = _load()
    for row in data["association_results"]:
        for method in ("pearson", "spearman", "kendall"):
            assert method in row["regret_vs_conditional_disagreement"]
        spearman = row["regret_vs_conditional_disagreement"]["spearman"]
        if spearman["estimate"] is not None:
            lo, hi = spearman["bootstrap_95_interval"]
            assert lo <= spearman["estimate"] <= hi
            assert spearman["valid_bootstrap_draws"] > 0


def test_state_depth_analysis_uses_48_worlds():
    data = _load()
    assert data["state_depth_results"]
    assert all(row["worlds"] == 48 for row in data["state_depth_results"])
