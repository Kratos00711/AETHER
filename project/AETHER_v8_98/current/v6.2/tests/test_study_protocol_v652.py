import numpy as np
import pytest

from aether_v6.study_protocol_v652 import (
    deterministic_group_folds,
    group_fold_labels,
    paired_episode_bootstrap,
    source_world_cluster_bootstrap,
    validate_compute_cost_record,
    validate_group_fold_partition,
)


def test_group_folds_are_deterministic_and_keep_duplicate_worlds_together():
    ids = [f"w{i}" for i in range(12) for _ in range(3)] + ["w0", "w4"]
    a = deterministic_group_folds(ids, n_splits=5, seed=19)
    b = deterministic_group_folds(ids, n_splits=5, seed=19)
    assert a == b
    validate_group_fold_partition(ids, a)
    labels = group_fold_labels(ids, n_splits=5, seed=19)
    for world in set(ids):
        assert len({labels[i] for i, item in enumerate(ids) if item == world}) == 1
    membership = {world: i for i, fold in enumerate(a) for world in fold}
    assert set(membership) == set(ids)
    for world in set(ids):
        assert sum(world in fold for fold in a) == 1


def test_group_fold_partition_rejects_leakage():
    with pytest.raises(ValueError, match="more than one fold"):
        validate_group_fold_partition(["a", "a", "b"], [["a"], ["a", "b"]])


def test_cluster_bootstrap_returns_source_world_blocks_and_is_reproducible():
    ids = ["a", "a", "b", "c", "c", "c"]
    d1, ix1 = source_world_cluster_bootstrap(ids, seed=7)
    d2, ix2 = source_world_cluster_bootstrap(ids, seed=7)
    assert d1 == d2 and ix1 == ix2
    selected = [ids[i] for i in ix1]
    # Every sampled draw contributes all rows belonging to that source world.
    cursor = 0
    for world in d1:
        block = [ids[i] for i in ix1[cursor:cursor + ids.count(world)]]
        assert block == [world] * ids.count(world)
        cursor += ids.count(world)
    assert cursor == len(ix1)


def test_paired_episode_bootstrap_uses_identical_episode_indices():
    rewards = {
        "baseline": {0: 1.0, 1: 2.0, 2: 3.0, 3: 4.0},
        "extended": {0: 1.5, 1: 2.5, 2: 3.5, 3: 4.5},
    }
    sampled, arrays = paired_episode_bootstrap(rewards, seed=42)
    assert len(sampled) == 4
    assert np.allclose(arrays["extended"] - arrays["baseline"], 0.5)


def test_paired_episode_bootstrap_rejects_unmatched_support():
    with pytest.raises(ValueError, match="identical"):
        paired_episode_bootstrap({"a": {1: 1.0}, "b": {2: 2.0}}, seed=1)


def test_compute_cost_record_requires_all_units_and_valid_values():
    valid = {
        "aggregate_cpu_seconds": 8.0,
        "elapsed_wall_seconds": 2.0,
        "coordination_seconds": 0.1,
        "peak_memory_bytes": 1024,
        "concurrency": 4,
        "deadline_seconds": 3.0,
        "deadline_missed": False,
    }
    validate_compute_cost_record(valid)
    with pytest.raises(ValueError, match="missing"):
        validate_compute_cost_record({"aggregate_cpu_seconds": 1.0})
    invalid = dict(valid, concurrency=0)
    with pytest.raises(ValueError, match="concurrency"):
        validate_compute_cost_record(invalid)


def test_cluster_bootstrap_supports_tuple_world_ids_without_numpy_shape_coercion():
    ids = [("world", 1), ("world", 1), ("world", 2), ("world", 3)]
    draws, row_indices = source_world_cluster_bootstrap(ids, seed=13)
    assert len(draws) == 3
    assert all(isinstance(item, tuple) for item in draws)
    selected = [ids[i] for i in row_indices]
    assert len(selected) == sum(ids.count(world) for world in draws)


def test_paired_bootstrap_rejects_nonfinite_reward_even_if_episode_not_sampled():
    rewards = {
        "baseline": {0: 1.0, 1: 2.0, 2: float("nan")},
        "extended": {0: 1.5, 1: 2.5, 2: 3.5},
    }
    # The full table must be validated; a seed that happens not to draw episode 2
    # must not allow malformed persisted outcomes through.
    with pytest.raises(ValueError, match="all episode rewards must be finite"):
        paired_episode_bootstrap(rewards, seed=0)


def test_paired_bootstrap_supports_tuple_episode_ids():
    rewards = {
        "baseline": {("episode", 0): 1.0, ("episode", 1): 2.0},
        "extended": {("episode", 0): 2.0, ("episode", 1): 3.0},
    }
    sampled, arrays = paired_episode_bootstrap(rewards, seed=9)
    assert len(sampled) == 2
    assert all(isinstance(item, tuple) for item in sampled)
    assert np.allclose(arrays["extended"] - arrays["baseline"], 1.0)


def test_compute_cost_record_rejects_fractional_memory_and_inconsistent_deadline():
    valid = {
        "aggregate_cpu_seconds": 8.0,
        "elapsed_wall_seconds": 2.0,
        "coordination_seconds": 0.1,
        "peak_memory_bytes": 1024,
        "concurrency": 4,
        "deadline_seconds": 3.0,
        "deadline_missed": False,
    }
    with pytest.raises(ValueError, match="integer byte count"):
        validate_compute_cost_record(dict(valid, peak_memory_bytes=1024.5))
    with pytest.raises(ValueError, match="must agree"):
        validate_compute_cost_record(dict(valid, deadline_seconds=1.0, deadline_missed=False))
