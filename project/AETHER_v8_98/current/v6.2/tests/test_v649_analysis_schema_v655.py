import numpy as np
import pytest
from sklearn.linear_model import Ridge

from aether_v6.v649_analysis_schema_v655 import (
    FEATURE_FIELDS,
    adapt_v649_run_records,
    run_v649_nested_grouped_cv,
    validate_v649_run_records,
)


def make_records(n_worlds=10, n_reps=2):
    rows = []
    for world in range(n_worlds):
        for rep in range(n_reps):
            x = float(world) + rep * 0.1
            rows.append({
                "row_id": f"row-{world}-{rep}",
                "depth": 3,
                "reward_model": "correlated_gaussian",
                "exploration": 0.5,
                "source_world_id": world,
                "replicate": rep,
                "tree_nodes_total": 20.0 + x,
                "search_wall_seconds": 0.1 + x / 100,
                "mean_visited_state_fraction": min(0.99, 0.4 + x / 100),
                "mean_peer_disagreement": min(0.99, 0.2 + x / 100),
                "mean_realized_return": 1.0 + 0.03 * x,
                "mean_evaluation_mc_se": 0.01,
            })
    return rows



def test_adapter_maps_exact_v649_result_row_fields_without_changing_world_group():
    raw = {
        "depth": 3, "reward_model": "correlated_gaussian", "world_index": 7,
        "exploration": 0.5, "replicate": 2, "mean_realized_return": 0.4,
        "mean_evaluation_mc_se": 0.01, "tree_nodes_total": 20.0,
        "search_wall_seconds": 0.2, "mean_visited_state_fraction": 0.7,
        "mean_peer_disagreement": 0.3,
    }
    row = adapt_v649_run_records([raw])[0]
    assert row["source_world_id"] == 7
    assert row["replicate"] == 2
    assert row["row_id"] == (3, "correlated_gaussian", 0.5, 7, 2)


def test_v649_schema_contract_recognizes_run_level_design():
    audit = validate_v649_run_records(make_records(), expected_worlds=10, expected_replicates=2)
    assert audit["schema"] == "aether_v649_run_level_v1"
    assert audit["n_rows"] == 20
    assert audit["n_conditions"] == 1
    assert audit["cells"][0]["n_source_worlds"] == 10
    assert audit["replicate_semantics"].startswith("repeated run")


def test_aggregate_summary_is_not_accepted_as_raw_training_data():
    with pytest.raises(ValueError, match="missing required fields"):
        validate_v649_run_records([{"depth": 3, "condition_results": []}], expected_worlds=None)


def test_duplicate_world_replicate_is_rejected():
    rows = make_records()
    duplicate = dict(rows[0])
    duplicate["row_id"] = "new-row-id"
    rows.append(duplicate)
    with pytest.raises(ValueError, match="duplicate replicate"):
        validate_v649_run_records(rows, expected_worlds=None, expected_replicates=None)


def test_unbalanced_replicate_structure_is_rejected():
    rows = make_records()
    rows.pop()
    with pytest.raises(ValueError, match="unbalanced"):
        validate_v649_run_records(rows, expected_worlds=None, expected_replicates=None)


def test_nonfinite_features_and_invalid_ranges_are_rejected():
    rows = make_records()
    rows[0]["mean_peer_disagreement"] = float("nan")
    with pytest.raises(ValueError, match="must be finite"):
        validate_v649_run_records(rows, expected_worlds=None, expected_replicates=None)
    rows = make_records()
    rows[0]["mean_visited_state_fraction"] = 1.2
    with pytest.raises(ValueError, match=r"must be in \[0, 1\]"):
        validate_v649_run_records(rows, expected_worlds=None, expected_replicates=None)


def test_nested_cv_adapter_uses_world_groups_and_emits_oof_predictions():
    result = run_v649_nested_grouped_cv(
        make_records(), Ridge(), param_grid={"alpha": [0.1, 1.0]},
        scoring=lambda model, X, y: -float(np.sqrt(np.mean((model.predict(X) - y) ** 2))),
        n_outer_splits=5, n_inner_splits=4,
        expected_worlds=10, expected_replicates=2,
    )
    cell = result["results"][0]
    nested = cell["nested_cv"]
    assert len(nested["oof_predictions"]) == 20
    assert sorted(set(nested["oof_fold"])) == [0, 1, 2, 3, 4]
    for audit in nested["fold_audit"]:
        assert set(audit["train_source_world_ids"]).isdisjoint(
            audit["validation_source_world_ids"]
        )
    assert cell["features"] == list(FEATURE_FIELDS)
    assert result["context_model_choice"] == "NOT_SPECIFIED; caller must freeze before analysis"
