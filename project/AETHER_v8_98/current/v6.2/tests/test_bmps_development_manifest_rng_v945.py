"""End-to-end synthetic proof of the manifest-bound BMPS optimizer path."""
from pathlib import Path

from aether_v6.bmps_protocol import run_bmps_multi_paper_protocol
from aether_v6.development_rng_manifest_v945 import (
    DevelopmentManifestBoundRNGServiceV945,
    canonical_development_manifest_sha256,
)
from aether_v6.rng_handoff_registry_v944 import SQLiteUInt32HandoffRegistry
from aether_v6.rng_manifest_bindings_v944 import ManifestRNGBindingsV944


def test_bmps_gp_optimizer_uses_registered_synthetic_manifest_handoffs(tmp_path: Path):
    protocol_sha = "b" * 64
    manifest = {
        "schema": "aether.synthetic-development-rng-manifest.v1",
        "classification": "development_synthetic_only",
        "execution_stage": "development",
        "manifest_id": "bmps-optimizer-synthetic-v945",
        "protocol_sha256": protocol_sha,
        "confirmatory_authorization": False,
        "seed_source": "caller_supplied_fixed_synthetic_values",
        "roots": [
            {"root_id": "optimizer-root", "rng_role": "optimizer", "seed": 1101},
            {"root_id": "training-root", "rng_role": "evaluation", "seed": 1202},
            {"root_id": "selection-root", "rng_role": "evaluation", "seed": 1303},
            {"root_id": "test-root", "rng_role": "evaluation", "seed": 1404},
        ],
    }
    service = DevelopmentManifestBoundRNGServiceV945.from_synthetic_manifest(
        manifest,
        expected_manifest_sha256=canonical_development_manifest_sha256(manifest),
        expected_protocol_sha256=protocol_sha,
    )
    bindings = ManifestRNGBindingsV944(
        service=service,
        registry=SQLiteUInt32HandoffRegistry(tmp_path / "synthetic_rng.sqlite"),
    )

    def deterministic_episode(seed, weights, **kwargs):
        return (float(seed % 5), 0, 0)
    deterministic_episode.manifest_rng_lineage_complete = True

    result = run_bmps_multi_paper_protocol(
        arms=2, cost=0.01, seed=None, horizon=3, bo_iterations=2,
        train_episodes=2, selection_top_k=1, selection_episodes=2,
        test_episodes=2, mc_samples=8, initial_random=1,
        manifest_rng_bindings=bindings,
        manifest_root_ids={
            "optimizer": "optimizer-root", "training": "training-root",
            "selection": "selection-root", "test": "test-root",
        },
        episode_runner=deterministic_episode,
    )

    lineage = result["rng_lineage"]
    assert result["classification"] == "development_replication_not_confirmatory"
    assert lineage["mode"] == "manifest_bound"
    assert lineage["gp_random_states"] == [
        lineage["gp_random_state_handoffs"][0]["seed_uint32"]
    ]
    assert "legacy_gp_random_state_rule" not in lineage
    audit = lineage["bindings_audit"]
    assert audit["service"]["classification"] == "development_synthetic_only"
    assert audit["service"]["confirmatory_authorization"] is False
    assert audit["collision_registry"]["registered_handoffs"] == 9
    assert all(
        item["manifest_sha256"] == canonical_development_manifest_sha256(manifest)
        for item in lineage["gp_random_state_handoffs"]
    )
