"""Strict row-level schema contract and nested-CV adapter for v6.49 diagnostics.

Development infrastructure only. The v6.49 aggregate JSON is not a row-level
training table; callers must supply the original persisted run-level records.
"""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

from .nested_grouped_cv_v654 import run_nested_grouped_cv

CONDITION_FIELDS = ("depth", "reward_model", "exploration")
IDENTITY_FIELDS = ("source_world_id", "replicate")
FEATURE_FIELDS = (
    "tree_nodes_total",
    "search_wall_seconds",
    "mean_visited_state_fraction",
    "mean_peer_disagreement",
)
OUTCOME_FIELD = "mean_realized_return"
MC_ERROR_FIELD = "mean_evaluation_mc_se"
REQUIRED_FIELDS = frozenset(
    ("row_id", *CONDITION_FIELDS, *IDENTITY_FIELDS, *FEATURE_FIELDS,
     OUTCOME_FIELD, MC_ERROR_FIELD)
)



def adapt_v649_run_records(raw_rows: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Map the exact in-memory v6.49 `result_rows` fields to the strict schema.

    The v6.49 experiment script builds these records in memory, but its checked-in
    aggregate JSON does not persist them. This adapter cannot reconstruct absent
    rows; it only normalizes a caller-supplied original row table.
    """
    adapted = []
    for i, row in enumerate(raw_rows):
        required = {
            "depth", "reward_model", "world_index", "exploration", "replicate",
            "mean_realized_return", "mean_evaluation_mc_se", "tree_nodes_total",
            "search_wall_seconds", "mean_visited_state_fraction",
            "mean_peer_disagreement",
        }
        missing = required.difference(row)
        if missing:
            raise ValueError(f"raw v6.49 row {i} missing fields: {sorted(missing)}")
        adapted.append({
            "row_id": (row["depth"], row["reward_model"], float(row["exploration"]),
                       row["world_index"], row["replicate"]),
            "depth": row["depth"],
            "reward_model": row["reward_model"],
            "exploration": row["exploration"],
            "source_world_id": row["world_index"],
            "replicate": row["replicate"],
            "tree_nodes_total": row["tree_nodes_total"],
            "search_wall_seconds": row["search_wall_seconds"],
            "mean_visited_state_fraction": row["mean_visited_state_fraction"],
            "mean_peer_disagreement": row["mean_peer_disagreement"],
            "mean_realized_return": row["mean_realized_return"],
            "mean_evaluation_mc_se": row["mean_evaluation_mc_se"],
        })
    return adapted

def validate_v649_run_records(
    records: Sequence[Mapping[str, Any]],
    *,
    expected_worlds: int | None = 96,
    expected_replicates: int | None = 8,
) -> dict[str, Any]:
    """Validate raw run-level records and return a compact schema audit.

    `source_world_id` is the grouping key. Replicate is a repeated run within
    world, never a grouping key. Each condition is depth × reward model ×
    exploration coefficient. Row IDs must be globally unique.
    """
    if not records:
        raise ValueError("run-level records are empty; aggregate summaries are not sufficient")
    seen_rows: set[Any] = set()
    cells: dict[tuple[Any, Any, Any], list[Mapping[str, Any]]] = defaultdict(list)
    for i, row in enumerate(records):
        if not isinstance(row, Mapping):
            raise ValueError(f"record {i} must be a mapping")
        missing = REQUIRED_FIELDS.difference(row)
        if missing:
            raise ValueError(f"record {i} missing required fields: {sorted(missing)}")
        row_id = row["row_id"]
        try:
            if row_id in seen_rows:
                raise ValueError(f"duplicate row_id: {row_id!r}")
            seen_rows.add(row_id)
        except TypeError as exc:
            raise ValueError("row_id must be a hashable scalar") from exc

        depth = row["depth"]
        if isinstance(depth, bool) or not isinstance(depth, (int, np.integer)) or depth < 1:
            raise ValueError(f"record {i}: depth must be a positive integer")
        model = row["reward_model"]
        if not isinstance(model, str) or not model.strip():
            raise ValueError(f"record {i}: reward_model must be a non-empty string")
        replicate = row["replicate"]
        if isinstance(replicate, bool) or not isinstance(replicate, (int, np.integer)) or replicate < 0:
            raise ValueError(f"record {i}: replicate must be a non-negative integer")
        world = row["source_world_id"]
        try:
            hash(world)
        except TypeError as exc:
            raise ValueError(f"record {i}: source_world_id must be hashable") from exc

        numeric_fields = (*FEATURE_FIELDS, OUTCOME_FIELD, MC_ERROR_FIELD, "exploration")
        for field in numeric_fields:
            value = row[field]
            if isinstance(value, bool) or not isinstance(value, (int, float, np.integer, np.floating)):
                raise ValueError(f"record {i}: {field} must be numeric")
            if not np.isfinite(float(value)):
                raise ValueError(f"record {i}: {field} must be finite")
        if float(row["exploration"]) <= 0:
            raise ValueError(f"record {i}: exploration must be positive")
        if float(row["tree_nodes_total"]) < 0 or float(row["search_wall_seconds"]) < 0:
            raise ValueError(f"record {i}: compute features cannot be negative")
        if float(row["mean_visited_state_fraction"]) < 0 or float(row["mean_visited_state_fraction"]) > 1:
            raise ValueError(f"record {i}: visited-state fraction must be in [0, 1]")
        if float(row["mean_peer_disagreement"]) < 0 or float(row["mean_peer_disagreement"]) > 1:
            raise ValueError(f"record {i}: peer disagreement must be in [0, 1]")
        if float(row[MC_ERROR_FIELD]) < 0:
            raise ValueError(f"record {i}: evaluation MC standard error cannot be negative")
        cells[(int(depth), model, float(row["exploration"]))].append(row)

    cell_audit = []
    for condition, rows in sorted(cells.items(), key=lambda item: repr(item[0])):
        world_reps: dict[Any, set[int]] = defaultdict(set)
        for row in rows:
            rep = int(row["replicate"])
            world = row["source_world_id"]
            if rep in world_reps[world]:
                raise ValueError(f"duplicate replicate {rep} for source world {world!r} in {condition!r}")
            world_reps[world].add(rep)
        worlds = set(world_reps)
        rep_sets = {tuple(sorted(v)) for v in world_reps.values()}
        if len(rep_sets) != 1:
            raise ValueError(f"condition {condition!r} has an unbalanced replicate structure")
        if expected_worlds is not None and len(worlds) != expected_worlds:
            raise ValueError(f"condition {condition!r}: expected {expected_worlds} worlds, found {len(worlds)}")
        observed_reps = len(next(iter(rep_sets)))
        if expected_replicates is not None and observed_reps != expected_replicates:
            raise ValueError(f"condition {condition!r}: expected {expected_replicates} replicates, found {observed_reps}")
        cell_audit.append({
            "condition": {"depth": condition[0], "reward_model": condition[1], "exploration": condition[2]},
            "n_rows": len(rows), "n_source_worlds": len(worlds),
            "replicate_ids_per_world": list(next(iter(rep_sets))),
        })

    return {
        "schema": "aether_v649_run_level_v1",
        "n_rows": len(records),
        "n_conditions": len(cells),
        "n_source_worlds_condition_sum": sum(c["n_source_worlds"] for c in cell_audit),
        "grouping_key": "source_world_id within depth × reward_model × exploration condition",
        "row_identity": "row_id (globally unique)",
        "replicate_semantics": "repeated run within source world; not a fold grouping key",
        "cells": cell_audit,
    }


def run_v649_nested_grouped_cv(
    records: Sequence[Mapping[str, Any]],
    estimator: Any,
    *,
    param_grid: Mapping[str, Sequence[Any]] | Sequence[Mapping[str, Sequence[Any]]] | None = None,
    scoring=None,
    n_outer_splits: int = 5,
    n_inner_splits: int = 4,
    seed: int = 6552026,
    expected_worlds: int | None = 96,
    expected_replicates: int | None = 8,
) -> dict[str, Any]:
    """Run nested source-world CV independently within each fixed v6.49 cell.

    The estimator, parameter grid, scoring function, and cell-wise analysis
    choice are caller-supplied. This adapter does not choose pooled vs separate
    context models, infer context weights, or authorize confirmatory inference.
    """
    audit = validate_v649_run_records(
        records, expected_worlds=expected_worlds,
        expected_replicates=expected_replicates,
    )
    grouped: dict[tuple[Any, Any, Any], list[Mapping[str, Any]]] = defaultdict(list)
    for row in records:
        key = (int(row["depth"]), row["reward_model"], float(row["exploration"]))
        grouped[key].append(row)

    results = []
    for cell_index, (condition, rows) in enumerate(sorted(grouped.items(), key=lambda item: repr(item[0]))):
        X = np.asarray([[float(row[f]) for f in FEATURE_FIELDS] for row in rows], dtype=float)
        y = np.asarray([float(row[OUTCOME_FIELD]) for row in rows], dtype=float)
        result = run_nested_grouped_cv(
            X, y,
            [row["source_world_id"] for row in rows],
            estimator,
            param_grid=param_grid,
            scoring=scoring,
            n_outer_splits=n_outer_splits,
            n_inner_splits=n_inner_splits,
            seed=seed + cell_index * 10007,
            maximize_score=True,
            row_ids=[row["row_id"] for row in rows],
        )
        results.append({
            "condition": {
                "depth": condition[0], "reward_model": condition[1],
                "exploration": condition[2],
            },
            "features": list(FEATURE_FIELDS),
            "outcome": OUTCOME_FIELD,
            "nested_cv": result,
        })
    return {
        "schema_audit": audit,
        "analysis_classification": "development-only; no confirmatory status implied",
        "context_model_choice": "NOT_SPECIFIED; caller must freeze before analysis",
        "results": results,
    }
