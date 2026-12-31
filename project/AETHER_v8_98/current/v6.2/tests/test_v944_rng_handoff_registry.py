import hashlib
import multiprocessing
import os
import sqlite3
import tempfile

import pytest

from aether_v6.rng_handoff_registry_v944 import HandoffRegistration, SQLiteUInt32HandoffRegistry


def _register_in_child(db_path, seed, root):
    registry = SQLiteUInt32HandoffRegistry(db_path)
    try:
        registry.register(manifest_sha256="a" * 64, seed_uint32=seed,
                          root_id=root, role="policy", purpose=f"decision-{root}")
        return "registered"
    except RuntimeError:
        return "collision"


def test_registry_rejects_duplicate_across_independent_instances(tmp_path):
    db = tmp_path / "handoffs.sqlite"
    first = SQLiteUInt32HandoffRegistry(db)
    second = SQLiteUInt32HandoffRegistry(db)
    first.register(manifest_sha256="a"*64, seed_uint32=42,
                   root_id="root-a", role="policy", purpose="decision-a")
    with pytest.raises(RuntimeError, match="collision"):
        second.register(manifest_sha256="a"*64, seed_uint32=42,
                        root_id="root-b", role="policy", purpose="decision-b")
    assert second.audit_record(manifest_sha256="a"*64)["registered_handoffs"] == 1


def test_registry_allows_same_uint32_under_distinct_manifest_hashes(tmp_path):
    registry = SQLiteUInt32HandoffRegistry(tmp_path / "handoffs.sqlite")
    registry.register(manifest_sha256="a"*64, seed_uint32=42,
                      root_id="root-a", role="policy", purpose="decision-a")
    registry.register(manifest_sha256="b"*64, seed_uint32=42,
                      root_id="root-b", role="policy", purpose="decision-b")
    assert registry.audit_record()["counts_by_manifest"] == {"a"*64: 1, "b"*64: 1}


def test_registry_rejects_duplicate_handoff_identity(tmp_path):
    registry = SQLiteUInt32HandoffRegistry(tmp_path / "handoffs.sqlite")
    registry.register(manifest_sha256="a"*64, seed_uint32=42,
                      root_id="root-a", role="policy", purpose="same")
    with pytest.raises(RuntimeError, match="identity"):
        registry.register(manifest_sha256="a"*64, seed_uint32=43,
                          root_id="root-a", role="policy", purpose="same")


def test_registry_validates_inputs(tmp_path):
    with pytest.raises(ValueError, match="file-backed"):
        SQLiteUInt32HandoffRegistry(":memory:")
    registry = SQLiteUInt32HandoffRegistry(tmp_path / "handoffs.sqlite")
    for seed in (-1, 2**32, True):
        with pytest.raises((ValueError, TypeError)):
            registry.register(manifest_sha256="a"*64, seed_uint32=seed,
                              root_id="r", role="policy", purpose="p")
    with pytest.raises(ValueError, match="SHA-256"):
        registry.register(manifest_sha256="bad", seed_uint32=1,
                          root_id="r", role="policy", purpose="p")


def test_registry_batch_registration_is_atomic(tmp_path):
    registry = SQLiteUInt32HandoffRegistry(tmp_path / "batch.sqlite")
    registry.register(manifest_sha256="a"*64, seed_uint32=7,
                      root_id="prior", role="evaluation", purpose="prior")
    batch = [
        HandoffRegistration("a"*64, 8, "new", "evaluation", "batch-0"),
        HandoffRegistration("a"*64, 7, "new", "evaluation", "batch-1"),
    ]
    with pytest.raises(RuntimeError, match="collision"):
        registry.register_many(batch)
    assert registry.audit_record(manifest_sha256="a"*64)["registered_handoffs"] == 1
    committed = registry.register_many([
        HandoffRegistration("a"*64, 8, "new", "evaluation", "batch-0"),
        HandoffRegistration("a"*64, 9, "new", "evaluation", "batch-1"),
    ])
    assert len(committed) == 2
    assert registry.audit_record(manifest_sha256="a"*64)["registered_handoffs"] == 3


def test_registry_rejects_duplicates_inside_batch_before_commit(tmp_path):
    registry = SQLiteUInt32HandoffRegistry(tmp_path / "batch-duplicates.sqlite")
    duplicate = HandoffRegistration("a"*64, 8, "same", "evaluation", "same-purpose")
    with pytest.raises(RuntimeError, match="within handoff batch"):
        registry.register_many([duplicate, duplicate])
    assert registry.audit_record(manifest_sha256="a"*64)["registered_handoffs"] == 0


def test_processes_sharing_registry_detect_collision_atomically(tmp_path):
    db = str(tmp_path / "shared.sqlite")
    ctx = multiprocessing.get_context("spawn")
    with ctx.Pool(2) as pool:
        results = pool.starmap(_register_in_child, [(db, 123456, "root-1"),
                                                    (db, 123456, "root-2")])
    assert sorted(results) == ["collision", "registered"]
    registry = SQLiteUInt32HandoffRegistry(db)
    assert registry.audit_record(manifest_sha256="a"*64)["registered_handoffs"] == 1
