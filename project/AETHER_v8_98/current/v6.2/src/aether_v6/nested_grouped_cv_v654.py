"""Leakage-auditable nested grouped cross-validation for AETHER v6.54.

Development infrastructure only. Groups are source-world IDs, never bootstrap
draw IDs. Preprocessing must be inside the supplied sklearn estimator/pipeline
so every transformer is fitted only on the relevant training partition.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
from sklearn.base import clone
from sklearn.model_selection import ParameterGrid

from .study_protocol_v652 import deterministic_group_folds, validate_group_fold_partition


ScoreFunction = Callable[[Any, np.ndarray, np.ndarray], float]


@dataclass(frozen=True)
class FoldAudit:
    stage: str
    outer_fold: int
    inner_fold: int | None
    train_source_world_ids: tuple[Any, ...]
    validation_source_world_ids: tuple[Any, ...]


def _stable_unique(values: Sequence[Any]) -> list[Any]:
    try:
        return sorted(set(values), key=lambda x: (type(x).__name__, repr(x)))
    except TypeError as exc:
        raise ValueError("source-world IDs must be hashable scalar identifiers") from exc


def _row_key(row_id: Any, draw_id: Any | None) -> Any:
    return (draw_id, row_id) if draw_id is not None else row_id


def validate_provenance(
    source_world_ids: Sequence[Any],
    row_ids: Sequence[Any],
    bootstrap_draw_ids: Sequence[Any] | None = None,
) -> None:
    """Validate source-world and row/draw provenance without conflating IDs."""
    if len(source_world_ids) != len(row_ids):
        raise ValueError("source_world_ids and row_ids must have equal length")
    if bootstrap_draw_ids is not None and len(bootstrap_draw_ids) != len(source_world_ids):
        raise ValueError("bootstrap_draw_ids must have one value per row")
    _stable_unique(source_world_ids)
    keys = [
        _row_key(row_id, None if bootstrap_draw_ids is None else bootstrap_draw_ids[i])
        for i, row_id in enumerate(row_ids)
    ]
    try:
        if len(set(keys)) != len(keys):
            raise ValueError("row provenance keys must be unique; include distinct bootstrap draw IDs")
    except TypeError as exc:
        raise ValueError("row IDs and bootstrap draw IDs must be hashable") from exc


def _score(estimator: Any, X: np.ndarray, y: np.ndarray, scoring: ScoreFunction | None) -> float:
    value = estimator.score(X, y) if scoring is None else scoring(estimator, X, y)
    value = float(value)
    if not np.isfinite(value):
        raise ValueError("scoring function returned a non-finite value")
    return value


def run_nested_grouped_cv(
    X: Any,
    y: Any,
    source_world_ids: Sequence[Any],
    estimator: Any,
    *,
    param_grid: Mapping[str, Sequence[Any]] | Sequence[Mapping[str, Sequence[Any]]] | None = None,
    scoring: ScoreFunction | None = None,
    n_outer_splits: int = 5,
    n_inner_splits: int = 4,
    seed: int = 0,
    maximize_score: bool = True,
    row_ids: Sequence[Any] | None = None,
    bootstrap_draw_ids: Sequence[Any] | None = None,
) -> dict[str, Any]:
    """Run nested CV with source-world grouping at both outer and inner levels.

    Candidate parameters are selected only using inner folds. Each outer test
    fold is scored once after refitting the selected candidate on all outer
    training rows. Returned audit records make group disjointness inspectable.

    Any imputation, scaling, feature selection, or other learned preprocessing
    MUST be part of ``estimator`` (normally an sklearn Pipeline). This function
    cannot detect preprocessing performed by the caller before invocation.
    """
    X_arr = np.asarray(X)
    y_arr = np.asarray(y)
    groups = list(source_world_ids)
    n = len(groups)
    if X_arr.ndim != 2:
        raise ValueError("X must be a two-dimensional feature matrix")
    if len(X_arr) != n or len(y_arr) != n:
        raise ValueError("X, y, and source_world_ids must have equal row counts")
    if n == 0:
        raise ValueError("dataset must not be empty")
    if row_ids is None:
        row_ids = list(range(n))
    else:
        row_ids = list(row_ids)
    draw_ids = None if bootstrap_draw_ids is None else list(bootstrap_draw_ids)
    validate_provenance(groups, row_ids, draw_ids)

    unique_groups = _stable_unique(groups)
    if n_outer_splits < 2 or len(unique_groups) < n_outer_splits:
        raise ValueError("unique source worlds must be at least n_outer_splits")
    if n_inner_splits < 2:
        raise ValueError("n_inner_splits must be >= 2")
    grid = list(ParameterGrid({} if param_grid is None else param_grid))
    if not grid:
        grid = [{}]

    outer_folds = deterministic_group_folds(
        groups, n_splits=n_outer_splits, seed=seed
    )
    validate_group_fold_partition(groups, outer_folds)

    oof_predictions = np.empty(len(y_arr), dtype=object)
    oof_predictions[:] = None
    oof_fold = np.full(n, -1, dtype=int)
    outer_results: list[dict[str, Any]] = []
    audit: list[FoldAudit] = []

    for outer_id, test_group_list in enumerate(outer_folds):
        test_groups = set(test_group_list)
        test_idx = np.asarray([i for i, group in enumerate(groups) if group in test_groups], dtype=int)
        train_idx = np.asarray([i for i, group in enumerate(groups) if group not in test_groups], dtype=int)
        train_groups = [groups[i] for i in train_idx]
        test_groups_observed = _stable_unique([groups[i] for i in test_idx])
        if set(train_groups) & set(test_groups_observed):
            raise AssertionError("outer source-world leakage detected")
        if len(_stable_unique(train_groups)) < n_inner_splits:
            raise ValueError(
                f"outer fold {outer_id} has fewer unique training worlds than n_inner_splits"
            )

        inner_folds = deterministic_group_folds(
            train_groups, n_splits=n_inner_splits, seed=seed + 1009 * (outer_id + 1)
        )
        validate_group_fold_partition(train_groups, inner_folds)

        candidate_results: list[dict[str, Any]] = []
        for candidate_id, params in enumerate(grid):
            inner_scores: list[float] = []
            for inner_id, val_group_list in enumerate(inner_folds):
                val_group_set = set(val_group_list)
                inner_train_local = np.asarray(
                    [i for i, group in enumerate(train_groups) if group not in val_group_set], dtype=int
                )
                inner_val_local = np.asarray(
                    [i for i, group in enumerate(train_groups) if group in val_group_set], dtype=int
                )
                inner_train_idx = train_idx[inner_train_local]
                inner_val_idx = train_idx[inner_val_local]
                inner_train_groups = _stable_unique([groups[i] for i in inner_train_idx])
                inner_val_groups = _stable_unique([groups[i] for i in inner_val_idx])
                if set(inner_train_groups) & set(inner_val_groups):
                    raise AssertionError("inner source-world leakage detected")
                audit.append(FoldAudit(
                    "inner", outer_id, inner_id,
                    tuple(inner_train_groups), tuple(inner_val_groups)
                ))
                fitted = clone(estimator).set_params(**params)
                fitted.fit(X_arr[inner_train_idx], y_arr[inner_train_idx])
                inner_scores.append(_score(
                    fitted, X_arr[inner_val_idx], y_arr[inner_val_idx], scoring
                ))
            mean_score = float(np.mean(inner_scores))
            candidate_results.append({
                "candidate_id": candidate_id,
                "params": dict(params),
                "inner_scores": inner_scores,
                "mean_inner_score": mean_score,
            })

        chooser = max if maximize_score else min
        best = chooser(candidate_results, key=lambda item: item["mean_inner_score"])
        final_model = clone(estimator).set_params(**best["params"])
        final_model.fit(X_arr[train_idx], y_arr[train_idx])
        audit.append(FoldAudit(
            "outer_refit", outer_id, None,
            tuple(_stable_unique(train_groups)), tuple(test_groups_observed)
        ))
        predictions = np.asarray(final_model.predict(X_arr[test_idx]))
        if len(predictions) != len(test_idx):
            raise AssertionError("estimator returned wrong number of outer predictions")
        for idx, prediction in zip(test_idx, predictions):
            if oof_fold[idx] != -1:
                raise AssertionError("row received more than one outer test prediction")
            oof_predictions[idx] = prediction
            oof_fold[idx] = outer_id
        outer_score = _score(final_model, X_arr[test_idx], y_arr[test_idx], scoring)
        outer_results.append({
            "outer_fold": outer_id,
            "train_source_world_ids": _stable_unique(train_groups),
            "test_source_world_ids": test_groups_observed,
            "best_params": dict(best["params"]),
            "inner_candidate_results": candidate_results,
            "outer_score": outer_score,
            "n_train_rows": int(len(train_idx)),
            "n_test_rows": int(len(test_idx)),
        })

    if np.any(oof_fold < 0):
        raise AssertionError("some rows did not receive exactly one outer test prediction")
    fold_manifest = [
        {
            "row_index": int(i),
            "row_id_type": type(row_ids[i]).__name__,
            "row_id_repr": repr(row_ids[i]),
            "bootstrap_draw_id_type": None if draw_ids is None else type(draw_ids[i]).__name__,
            "bootstrap_draw_id_repr": None if draw_ids is None else repr(draw_ids[i]),
            "source_world_id_type": type(groups[i]).__name__,
            "source_world_id_repr": repr(groups[i]),
            "outer_fold": int(oof_fold[i]),
        }
        for i in range(n)
    ]
    return {
        "oof_predictions": oof_predictions.tolist(),
        "oof_fold": oof_fold.tolist(),
        "fold_manifest": fold_manifest,
        "outer_results": outer_results,
        "fold_audit": [
            {
                "stage": item.stage,
                "outer_fold": item.outer_fold,
                "inner_fold": item.inner_fold,
                "train_source_world_ids": list(item.train_source_world_ids),
                "validation_source_world_ids": list(item.validation_source_world_ids),
            }
            for item in audit
        ],
        "mean_outer_score": float(np.mean([item["outer_score"] for item in outer_results])),
        "n_rows": n,
        "n_source_worlds": len(unique_groups),
        "seed": int(seed),
        "protocol": "nested_grouped_cv_source_world_v1",
    }
