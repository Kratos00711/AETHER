import numpy as np
import pytest
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from aether_v6.nested_grouped_cv_v654 import (
    run_nested_grouped_cv,
    validate_provenance,
)


class FitGroupRecorder(TransformerMixin, BaseEstimator):
    fit_groups = []

    def fit(self, X, y=None):
        type(self).fit_groups.append(tuple(sorted(set(np.asarray(X)[:, 0].astype(int)))))
        return self

    def transform(self, X):
        return np.asarray(X)


def make_data(n_worlds=20, rows_per_world=3):
    rng = np.random.default_rng(20261203)
    groups = np.repeat(np.arange(n_worlds), rows_per_world)
    X = np.column_stack([
        groups.astype(float),
        rng.normal(size=len(groups)),
        rng.normal(size=len(groups)),
    ])
    y = 0.25 * X[:, 1] - 0.4 * X[:, 2] + rng.normal(scale=0.1, size=len(groups))
    return X, y, groups


def test_nested_cv_has_complete_oof_predictions_and_disjoint_group_folds():
    X, y, groups = make_data()
    estimator = Pipeline([
        ("scale", StandardScaler()),
        ("ridge", Ridge()),
    ])
    result = run_nested_grouped_cv(
        X, y, groups, estimator,
        param_grid={"ridge__alpha": [0.1, 1.0, 10.0]},
        scoring=lambda model, xv, yv: -float(np.mean((model.predict(xv) - yv) ** 2)),
        n_outer_splits=5, n_inner_splits=4, seed=17,
    )
    assert len(result["oof_predictions"]) == len(y)
    assert set(result["oof_fold"]) == set(range(5))
    assert np.isfinite(result["mean_outer_score"])
    assert all(f["best_params"]["ridge__alpha"] in [0.1, 1.0, 10.0] for f in result["outer_results"])
    for fold in result["fold_audit"]:
        assert set(fold["train_source_world_ids"]).isdisjoint(fold["validation_source_world_ids"])


def test_preprocessing_is_fitted_only_inside_each_training_partition():
    X, y, groups = make_data(n_worlds=12, rows_per_world=2)
    FitGroupRecorder.fit_groups = []
    estimator = Pipeline([
        ("recorder", FitGroupRecorder()),
        ("scale", StandardScaler()),
        ("ridge", Ridge()),
    ])
    result = run_nested_grouped_cv(
        X, y, groups, estimator,
        param_grid={"ridge__alpha": [1.0]},
        scoring=lambda model, xv, yv: -float(np.mean((model.predict(xv) - yv) ** 2)),
        n_outer_splits=3, n_inner_splits=3, seed=9,
    )
    expected = [
        tuple(sorted(item["train_source_world_ids"]))
        for item in result["fold_audit"]
    ]
    assert sorted(FitGroupRecorder.fit_groups) == sorted(expected)


def test_bootstrap_copies_keep_source_world_grouping_and_distinct_draw_provenance():
    source = ["A", "A", "B", "C", "C", "D", "E", "F", "G", "H"]
    row_ids = [0, 1, 0, 0, 1, 0, 0, 0, 0, 0]
    draw_ids = ["d1", "d1", "d2", "d3", "d3", "d4", "d5", "d6", "d7", "d8"]
    validate_provenance(source, row_ids, draw_ids)
    X = np.arange(len(source) * 2, dtype=float).reshape(len(source), 2)
    y = X[:, 0] * 0.5
    result = run_nested_grouped_cv(
        X, y, source, Ridge(),
        n_outer_splits=3, n_inner_splits=2, seed=2,
        row_ids=row_ids, bootstrap_draw_ids=draw_ids,
    )
    fold_by_world = {}
    for world, fold in zip(source, result["oof_fold"]):
        fold_by_world.setdefault(world, set()).add(fold)
    assert all(len(folds) == 1 for folds in fold_by_world.values())


def test_duplicate_row_provenance_requires_distinct_draw_ids():
    with pytest.raises(ValueError, match="row provenance keys must be unique"):
        validate_provenance(["A", "A"], [7, 7])
    validate_provenance(["A", "A"], [7, 7], ["draw-1", "draw-2"])


def test_nested_cv_rejects_insufficient_unique_source_worlds():
    X, y, groups = make_data(n_worlds=5, rows_per_world=2)
    with pytest.raises(ValueError, match="unique source worlds"):
        run_nested_grouped_cv(X, y, groups, Ridge(), n_outer_splits=6, n_inner_splits=2)


def test_nested_cv_is_deterministic_for_fixed_seed_and_data():
    X, y, groups = make_data()
    estimator = Ridge()
    kwargs = dict(n_outer_splits=5, n_inner_splits=3, seed=123,
                  param_grid={"alpha": [0.01, 0.1, 1.0]})
    first = run_nested_grouped_cv(X, y, groups, estimator, **kwargs)
    second = run_nested_grouped_cv(X, y, groups, estimator, **kwargs)
    assert first["oof_fold"] == second["oof_fold"]
    assert first["fold_manifest"] == second["fold_manifest"]
    assert np.allclose(first["oof_predictions"], second["oof_predictions"])
    assert [f["best_params"] for f in first["outer_results"]] == [
        f["best_params"] for f in second["outer_results"]
    ]
