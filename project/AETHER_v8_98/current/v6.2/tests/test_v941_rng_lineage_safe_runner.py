import numpy as np
import pytest

from aether_v6.rng_lineage_v941 import UInt32HandoffRegistry, child_uint32, seedsequence_record
from aether_v6.bmps_paired_resource_runner_v941 import run_paired_development_episode_lineage_safe_v941


def test_registry_rejects_cross_role_uint32_collision():
    registry = UInt32HandoffRegistry()
    assert registry.register(17, role="bmps") == 17
    with pytest.raises(RuntimeError, match="collision"):
        registry.register(17, role="aether")


def test_registry_rejects_invalid_values():
    registry = UInt32HandoffRegistry()
    for value in (True, -1, 2**32, 1.5):
        with pytest.raises((TypeError, ValueError)):
            registry.register(value, role="bad")


def test_child_records_preserve_seedsequence_spawn_key():
    parent = np.random.SeedSequence(941)
    registry = UInt32HandoffRegistry()
    value, record = child_uint32(parent, role="test_child", registry=registry)
    assert 0 <= value < 2**32
    assert record["spawn_key"] == [0]
    assert record["role"] == "test_child"
    assert parent.n_children_spawned == 1


def test_lineage_safe_runner_records_both_policy_streams_and_handoffs():
    out = run_paired_development_episode_lineage_safe_v941(
        941, arms=2, horizon=5, cost=0.01, mc_samples=256, aether_mc_samples=256
    )
    lineage = out["rng_lineage"]
    assert lineage["root"]["role"] == "development_root"
    assert lineage["world"]["spawn_key"] == [0]
    assert lineage["potential_outcomes"]["spawn_key"] == [1]
    roles = [x["role"] for x in lineage["legacy_uint32_handoffs"]]
    assert any(r.startswith("bmps_decision_") for r in roles)
    assert any(r.startswith("aether_decision_") for r in roles)
    seeds = [x["seed_uint32"] for x in lineage["legacy_uint32_handoffs"]]
    assert len(seeds) == len(set(seeds)) == out["legacy_uint32_handoff_count"]
    assert out["classification"] == "development_pairing_smoke_not_confirmatory"


def test_lineage_safe_runner_rejects_invalid_seed():
    with pytest.raises(ValueError, match="seed"):
        run_paired_development_episode_lineage_safe_v941(True)
