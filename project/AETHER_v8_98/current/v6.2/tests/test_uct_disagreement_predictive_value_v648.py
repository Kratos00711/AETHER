import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "results/dev/uct_disagreement_predictive_value_v6_48.json"


def test_v648_result_has_all_conditions_and_world_grouping():
    d = json.loads(RESULT.read_text())
    assert d["experiment"] == "uct_disagreement_incremental_predictive_value_v6_48"
    assert len(d["condition_results"]) == 12
    assert d["design"]["grouped_cv_folds"] == 5
    assert "all runs from a world remain in one fold" in d["design"]["fold_assignment"]
    assert d["validation"]["all_cv_predictions_out_of_world"] is True


def test_v648_disagreement_reduces_heldout_rmse_in_all_cells():
    d = json.loads(RESULT.read_text())
    for r in d["condition_results"]:
        assert r["heldout_rmse_plus_disagreement"] < r["heldout_rmse_baseline"]
        lo, hi = r["rmse_improvement_cluster_bootstrap_95_interval"]
        assert lo > 0 and hi > lo


def test_v648_features_and_sample_counts_are_explicit():
    d = json.loads(RESULT.read_text())
    assert d["design"]["worlds_per_condition"] == 96
    assert d["design"]["runs_per_world_coefficient"] == 8
    assert d["design"]["baseline_predictors"] == [
        "tree_nodes_total", "search_wall_seconds", "mean_visited_state_fraction"
    ]
    assert d["design"]["incremental_predictor"] == "mean_peer_disagreement"
    assert "Action-value gaps were not logged consistently" in " ".join(d["limitations"])
