"""Paired source-world bootstrap around the complete nested-CV procedure.

Development-only analysis infrastructure. Each bootstrap draw reruns inner
model selection, outer refitting, and out-of-fold prediction. Repeated draws
of a source world retain the original source_world_id for fold grouping and
receive a separate bootstrap_draw_id for row provenance.
"""
from __future__ import annotations

from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import tempfile
from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
from sklearn.metrics import mean_squared_error

from .nested_grouped_cv_v654 import run_nested_grouped_cv
from .v649_analysis_schema_v655 import (
    FEATURE_FIELDS,
    OUTCOME_FIELD,
    validate_v649_run_records,
)


def _cell_key(row: Mapping[str, Any]) -> tuple[int, str, float]:
    return (int(row["depth"]), str(row["reward_model"]), float(row["exploration"]))


def _matrix(rows: Sequence[Mapping[str, Any]]) -> tuple[np.ndarray, np.ndarray, list[Any], list[Any]]:
    X = np.asarray([[float(row[field]) for field in FEATURE_FIELDS] for row in rows], dtype=float)
    y = np.asarray([float(row[OUTCOME_FIELD]) for row in rows], dtype=float)
    groups = [row["source_world_id"] for row in rows]
    row_ids = [row["row_id"] for row in rows]
    return X, y, groups, row_ids


def _default_neg_mse(estimator: Any, X: np.ndarray, y: np.ndarray) -> float:
    return -float(mean_squared_error(y, estimator.predict(X)))


def _run_one(
    rows: Sequence[Mapping[str, Any]], estimator: Any, *, param_grid: Any,
    scoring: Any, n_outer_splits: int, n_inner_splits: int, seed: int,
    bootstrap_draw_ids: Sequence[Any] | None = None,
) -> dict[str, Any]:
    X, y, groups, row_ids = _matrix(rows)
    result = run_nested_grouped_cv(
        X, y, groups, estimator,
        param_grid=param_grid,
        scoring=_default_neg_mse if scoring is None else scoring,
        n_outer_splits=n_outer_splits,
        n_inner_splits=n_inner_splits,
        seed=seed,
        maximize_score=True,
        row_ids=row_ids,
        bootstrap_draw_ids=bootstrap_draw_ids,
    )
    predictions = np.asarray(result["oof_predictions"], dtype=float)
    if predictions.shape != y.shape or not np.all(np.isfinite(predictions)):
        raise ValueError("nested-CV returned invalid out-of-fold predictions")
    return {
        "rmse": float(np.sqrt(mean_squared_error(y, predictions))),
        "n_rows": int(len(y)),
        "n_source_worlds": int(len(set(groups))),
        "nested_cv": result,
    }


def paired_cluster_bootstrap_nested_cv(
    records: Sequence[Mapping[str, Any]],
    estimator_a: Any,
    estimator_b: Any,
    *,
    param_grid_a: Any = None,
    param_grid_b: Any = None,
    scoring_a: Any = None,
    scoring_b: Any = None,
    n_bootstrap: int = 200,
    n_outer_splits: int = 5,
    n_inner_splits: int = 4,
    seed: int | None = None,
    max_resample_attempts: int = 1000,
    manifest_rng_bindings=None,
    bootstrap_root_id: str | None = None,
    evaluation_root_id: str | None = None,
    legacy_rng_mode: str | None = None,
) -> dict[str, Any]:
    """Estimate paired RMSE difference with full nested-CV refitting per draw.

    Input must contain exactly one fixed depth × reward-model × exploration
    condition. Source worlds are sampled with replacement as clusters. Every
    repeated copy of a world remains in the same CV group (original ID), while
    its draw ordinal disambiguates repeated row provenance. Invalid resamples
    with too few distinct worlds are retried and counted.

    Difference convention: delta_rmse = RMSE(A) - RMSE(B); negative values
    favor A. Percentile intervals are descriptive development uncertainty,
    not confirmatory inference or an authorization to make a paper claim.
    Legacy seed use is blocked unless explicitly selected with
    ``legacy_rng_mode='historical_compatibility'``.
    """
    if isinstance(n_bootstrap, bool) or not isinstance(n_bootstrap, int) or n_bootstrap < 20:
        raise ValueError("n_bootstrap must be an integer >= 20")
    if isinstance(max_resample_attempts, bool) or not isinstance(max_resample_attempts, int) or max_resample_attempts < 1:
        raise ValueError("max_resample_attempts must be a positive integer")
    audit = validate_v649_run_records(records, expected_worlds=None, expected_replicates=None)
    grouped: dict[tuple[int, str, float], list[Mapping[str, Any]]] = defaultdict(list)
    for row in records:
        grouped[_cell_key(row)].append(row)
    if len(grouped) != 1:
        raise ValueError("bootstrap input must contain exactly one fixed condition cell")
    cell, rows = next(iter(grouped.items()))
    by_world: dict[Any, list[Mapping[str, Any]]] = defaultdict(list)
    for row in rows:
        by_world[row["source_world_id"]].append(row)
    worlds = sorted(by_world, key=lambda value: (type(value).__name__, repr(value)))
    if len(worlds) < max(n_outer_splits, n_inner_splits + 1):
        raise ValueError("too few distinct source worlds for requested nested-CV folds")

    manifest_mode = manifest_rng_bindings is not None
    if legacy_rng_mode not in {None, "historical_compatibility"}:
        raise ValueError("legacy_rng_mode must be None or historical_compatibility")
    if manifest_mode:
        if seed is not None:
            raise ValueError("seed must be None when manifest_rng_bindings are supplied")
        if legacy_rng_mode is not None:
            raise ValueError("legacy_rng_mode cannot be combined with manifest RNG bindings")
        if not isinstance(bootstrap_root_id, str) or not bootstrap_root_id.strip():
            raise ValueError("bootstrap_root_id is required in manifest-bound mode")
        if not isinstance(evaluation_root_id, str) or not evaluation_root_id.strip():
            raise ValueError("evaluation_root_id is required in manifest-bound mode")
        if not callable(getattr(manifest_rng_bindings, "generator", None)):
            raise TypeError("manifest_rng_bindings must provide generator(root_id, role, purpose)")
        rng, bootstrap_record = manifest_rng_bindings.generator(
            root_id=bootstrap_root_id, role="bootstrap", purpose="nested-cv-cluster-resampling")
        if getattr(manifest_rng_bindings, "handoff_scope", None) != "shared_sqlite_manifest_registry":
            raise TypeError("manifest RNG bindings must durably register nested-CV uint32 handoffs")
        if not callable(getattr(manifest_rng_bindings, "uint32_seeds", None)):
            raise TypeError("manifest_rng_bindings must provide uint32_seeds(...)")
        fold_values, evaluation_record = manifest_rng_bindings.uint32_seeds(
            root_id=evaluation_root_id, role="evaluation",
            purpose="nested-cv-fold-random-states", count=n_bootstrap + 1)
        fold_values = [int(x) for x in fold_values]
        if len(set(fold_values)) != len(fold_values):
            raise RuntimeError("duplicate manifest-bound nested-CV fold seed")
        point_seed = fold_values[0]
        fold_seeds: list[int] = []
        fold_seed_iter = iter(fold_values[1:])
        rng_lineage = {"mode": "manifest_bound", "bootstrap_root_id": bootstrap_root_id,
                       "evaluation_root_id": evaluation_root_id,
                       "streams": [bootstrap_record, evaluation_record]}
    else:
        if bootstrap_root_id is not None or evaluation_root_id is not None:
            raise ValueError("manifest root IDs require manifest_rng_bindings")
        if legacy_rng_mode != "historical_compatibility":
            raise ValueError("legacy RNG requires explicit legacy_rng_mode='historical_compatibility'")
        if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
            raise ValueError("seed must be a non-negative integer")
        rng = np.random.default_rng(seed)
        point_seed = seed
        fold_seeds = []
        rng_lineage = {"mode": "legacy_seed", "seed": seed}

    # Point estimates use the original, unresampled development dataset.
    point_a = _run_one(rows, estimator_a, param_grid=param_grid_a, scoring=scoring_a,
                       n_outer_splits=n_outer_splits, n_inner_splits=n_inner_splits, seed=point_seed)
    point_b = _run_one(rows, estimator_b, param_grid=param_grid_b, scoring=scoring_b,
                       n_outer_splits=n_outer_splits, n_inner_splits=n_inner_splits, seed=point_seed)

    deltas: list[float] = []
    rmse_a_values: list[float] = []
    rmse_b_values: list[float] = []
    attempts = 0
    rejected = 0
    while len(deltas) < n_bootstrap:
        attempts += 1
        if attempts > n_bootstrap * max_resample_attempts:
            raise RuntimeError("could not obtain enough valid grouped bootstrap resamples")
        sampled_indices = rng.integers(0, len(worlds), size=len(worlds))
        sampled_worlds = [worlds[int(index)] for index in sampled_indices]
        distinct_worlds = set(sampled_worlds)
        if len(distinct_worlds) < max(n_outer_splits, n_inner_splits + 1):
            rejected += 1
            continue
        boot_rows: list[Mapping[str, Any]] = []
        boot_draw_ids: list[int] = []
        for draw_id, world in enumerate(sampled_worlds):
            for row in by_world[world]:
                boot_rows.append(row)
                boot_draw_ids.append(draw_id)
        # Same folds and sampled clusters for A and B make this a paired contrast.
        if manifest_mode:
            fold_seed = next(fold_seed_iter)
            fold_seeds.append(fold_seed)
        else:
            fold_seed = seed + len(deltas) + 1
        boot_a = _run_one(
            boot_rows, estimator_a, param_grid=param_grid_a, scoring=scoring_a,
            n_outer_splits=n_outer_splits, n_inner_splits=n_inner_splits,
            seed=fold_seed, bootstrap_draw_ids=boot_draw_ids,
        )
        boot_b = _run_one(
            boot_rows, estimator_b, param_grid=param_grid_b, scoring=scoring_b,
            n_outer_splits=n_outer_splits, n_inner_splits=n_inner_splits,
            seed=fold_seed, bootstrap_draw_ids=boot_draw_ids,
        )
        rmse_a_values.append(boot_a["rmse"])
        rmse_b_values.append(boot_b["rmse"])
        deltas.append(boot_a["rmse"] - boot_b["rmse"])

    delta_array = np.asarray(deltas, dtype=float)
    return {
        "schema": "aether_paired_full_pipeline_cluster_bootstrap_v659_v1",
        "analysis_classification": "development-only; not confirmatory inference",
        "rng_lineage": {**rng_lineage, "point_fold_seed": point_seed,
                        "bootstrap_fold_seeds": list(fold_seeds),
                        "bindings_audit": (manifest_rng_bindings.audit_record() if manifest_mode else None)},
        "condition": {"depth": cell[0], "reward_model": cell[1], "exploration": cell[2]},
        "estimand": "paired difference in source-world-bootstrap nested-CV RMSE; A minus B",
        "difference_sign": "negative favors estimator_a",
        "n_original_rows": len(rows),
        "n_original_source_worlds": len(worlds),
        "n_bootstrap_requested": n_bootstrap,
        "n_bootstrap_valid": len(deltas),
        "n_resample_attempts": attempts,
        "n_resamples_rejected_for_insufficient_distinct_worlds": rejected,
        "point_estimates": {"rmse_a": point_a["rmse"], "rmse_b": point_b["rmse"],
                            "delta_rmse_a_minus_b": point_a["rmse"] - point_b["rmse"]},
        "bootstrap_summary": {
            "mean_delta_rmse": float(np.mean(delta_array)),
            "bootstrap_se_delta_rmse": float(np.std(delta_array, ddof=1)),
            "percentile_95_ci": [float(x) for x in np.quantile(delta_array, [0.025, 0.975])],
            "mean_rmse_a": float(np.mean(rmse_a_values)),
            "mean_rmse_b": float(np.mean(rmse_b_values)),
        },
        "bootstrap_deltas": deltas,
        "source_world_grouping": "original source_world_id retained across repeated bootstrap draws",
        "row_provenance": "(bootstrap_draw_id, original row_id); draw ID is never the CV grouping key",
        "refitting": "inner candidate selection and outer training refit repeated for every model and bootstrap draw",
        "schema_audit": audit,
        "seed": seed,
    }


def write_development_report_json(result: Mapping[str, Any], output_path: str | Path) -> dict[str, Any]:
    """Write a development-only result report atomically without overwriting.

    The report is a software/research-development artifact. It is deliberately
    impossible to relabel this writer's output as confirmatory through an input
    field; the classification is fixed by this module.
    """
    if result.get("analysis_classification") != "development-only; not confirmatory inference":
        raise ValueError("only v6.59 development-only analysis results may be written")
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError("refusing to overwrite an existing development report")
    payload = dict(result)
    payload["report_classification"] = "development-only; not confirmatory inference"
    encoded = (json.dumps(payload, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent, prefix=output.name, suffix=".tmp", delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        # Exclusive creation prevents replacing a report created by another process.
        try:
            os.link(temporary, output)
        except FileExistsError:
            raise FileExistsError("refusing to overwrite an existing development report")
        return {"path": str(output), "sha256": hashlib.sha256(encoded).hexdigest(),
                "size_bytes": len(encoded), "classification": payload["report_classification"]}
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
