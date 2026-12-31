"""Auditable statistical protocol primitives for AETHER v6.52.

These utilities are development infrastructure only. They do not generate
worlds, UCT searches, evaluation outcomes, or confirmatory seeds.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np


def deterministic_group_folds(
    source_world_ids: Sequence[Any], *, n_splits: int = 5, seed: int = 0
) -> list[list[Any]]:
    """Assign unique source worlds to balanced folds deterministically.

    Repeated rows (including bootstrap duplicates) sharing a source-world ID
    are necessarily assigned to the same fold. Fold membership is based on
    unique source IDs, never on row or bootstrap-draw IDs.
    """
    if n_splits < 2:
        raise ValueError("n_splits must be >= 2")
    ids = list(source_world_ids)
    if not ids:
        raise ValueError("source_world_ids must not be empty")
    unique = sorted(set(ids), key=lambda x: (type(x).__name__, repr(x)))
    if len(unique) < n_splits:
        raise ValueError("number of unique source worlds must be >= n_splits")
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(unique))
    shuffled = [unique[int(i)] for i in order]
    return [[shuffled[int(i)] for i in chunk]
            for chunk in np.array_split(np.arange(len(shuffled)), n_splits)]


def validate_group_fold_partition(
    source_world_ids: Sequence[Any], folds: Sequence[Sequence[Any]]
) -> None:
    """Raise if folds omit/duplicate a source world or split its copies."""
    ids = set(source_world_ids)
    flat = [world for fold in folds for world in fold]
    if len(flat) != len(set(flat)):
        raise ValueError("a source world appears in more than one fold")
    if set(flat) != ids:
        raise ValueError("folds must partition exactly the observed source worlds")



def group_fold_labels(
    source_world_ids: Sequence[Any], *, n_splits: int = 5, seed: int = 0
) -> np.ndarray:
    """Return one fold label per row, guaranteeing source-world grouping."""
    folds = deterministic_group_folds(source_world_ids, n_splits=n_splits, seed=seed)
    validate_group_fold_partition(source_world_ids, folds)
    fold_by_world = {world: fold_id for fold_id, fold in enumerate(folds) for world in fold}
    labels = np.asarray([fold_by_world[world] for world in source_world_ids], dtype=int)
    observed: dict[Any, int] = {}
    for world, label in zip(source_world_ids, labels):
        previous = observed.setdefault(world, int(label))
        if previous != int(label):
            raise AssertionError("internal error: source-world rows split across folds")
    return labels


def source_world_cluster_bootstrap(
    source_world_ids: Sequence[Any], *, seed: int
) -> tuple[list[Any], list[int]]:
    """Resample source-world clusters and return draw IDs plus source row indices.

    A world sampled multiple times yields repeated row blocks, but every copy
    retains the same source-world ID and therefore must share one CV fold.
    Returned row indices preserve the original row order within each draw.
    """
    ids = list(source_world_ids)
    if not ids:
        raise ValueError("source_world_ids must not be empty")
    unique = sorted(set(ids), key=lambda x: (type(x).__name__, repr(x)))
    rng = np.random.default_rng(seed)
    # Sample integer positions rather than coercing IDs into a NumPy array.
    # This supports tuple-valued and mixed scalar IDs without accidental
    # multidimensional object arrays or NumPy coercion.
    draw_positions = rng.integers(0, len(unique), size=len(unique))
    draws = [unique[int(position)] for position in draw_positions]
    row_indices: list[int] = []
    for world in draws:
        row_indices.extend(i for i, source in enumerate(ids) if source == world)
    return draws, row_indices


def paired_episode_bootstrap(
    rewards_by_policy: Mapping[str, Mapping[Any, float]], *, seed: int
) -> tuple[list[Any], dict[str, np.ndarray]]:
    """Jointly resample shared episode IDs across policies.

    Strictly requires identical episode-ID support for all policies. The same
    sampled episode sequence is applied to every policy, preserving common-
    random-number pairing and cross-policy covariance.
    """
    if len(rewards_by_policy) < 2:
        raise ValueError("at least two policies are required for paired resampling")
    names = list(rewards_by_policy)
    supports = [set(rewards_by_policy[name]) for name in names]
    if not supports[0] or any(s != supports[0] for s in supports[1:]):
        raise ValueError("all policies must have identical non-empty episode-ID support")
    episode_ids = sorted(supports[0], key=lambda x: (type(x).__name__, repr(x)))
    rng = np.random.default_rng(seed)
    # Validate the complete persisted outcome table, not only the episodes
    # drawn in this particular bootstrap replicate.
    for name in names:
        for episode, reward in rewards_by_policy[name].items():
            if isinstance(reward, bool) or not isinstance(reward, (int, float, np.number)) or not np.isfinite(reward):
                raise ValueError(f"all episode rewards must be finite numeric values; invalid {name}/{episode}")
    # Integer-position sampling preserves arbitrary hashable episode IDs.
    sampled_positions = rng.integers(0, len(episode_ids), size=len(episode_ids))
    sampled_ids = [episode_ids[int(i)] for i in sampled_positions]
    arrays = {
        name: np.asarray([float(rewards_by_policy[name][episode]) for episode in sampled_ids], dtype=float)
        for name in names
    }
    return sampled_ids, arrays


_REQUIRED_COST_FIELDS = {
    "aggregate_cpu_seconds", "elapsed_wall_seconds", "coordination_seconds",
    "peak_memory_bytes", "concurrency", "deadline_seconds", "deadline_missed",
}


def validate_compute_cost_record(record: Mapping[str, Any]) -> None:
    """Validate a complete, unit-explicit compute-cost record."""
    missing = _REQUIRED_COST_FIELDS - set(record)
    if missing:
        raise ValueError(f"missing compute-cost fields: {sorted(missing)}")
    for key in ("aggregate_cpu_seconds", "elapsed_wall_seconds",
                "coordination_seconds", "peak_memory_bytes", "deadline_seconds"):
        value = record[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not np.isfinite(value) or value < 0:
            raise ValueError(f"{key} must be a finite non-negative number")
    if isinstance(record["concurrency"], bool) or not isinstance(record["concurrency"], int) or record["concurrency"] < 1:
        raise ValueError("concurrency must be a positive integer")
    if not isinstance(record["deadline_missed"], bool):
        raise ValueError("deadline_missed must be boolean")
    memory = record["peak_memory_bytes"]
    if isinstance(memory, bool) or not isinstance(memory, (int, np.integer)):
        raise ValueError("peak_memory_bytes must be an integer byte count")
    expected_miss = record["elapsed_wall_seconds"] > record["deadline_seconds"]
    if record["deadline_missed"] != expected_miss:
        raise ValueError("deadline_missed must agree with elapsed_wall_seconds > deadline_seconds")
    if record["elapsed_wall_seconds"] > 0 and record["aggregate_cpu_seconds"] == 0:
        raise ValueError("positive elapsed time with zero aggregate CPU time requires explicit justification")
