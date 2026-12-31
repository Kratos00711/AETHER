import hashlib
import json
from pathlib import Path
import numpy as np
import pytest

from aether_v6.rng_manifest_service_v942 import ManifestBoundRNGService
from aether_v6.rng_handoff_registry_v944 import SQLiteUInt32HandoffRegistry
from aether_v6.rng_manifest_bindings_v944 import ManifestRNGBindingsV944
from aether_v6.bmps_paired_resource_runner_v943 import run_paired_manifest_bound_development_episode_v943
from aether_v6.bmps_depth2_paired_development_v947 import run_paired_manifest_bound_depth2_development_episode_v947


def make_service():
    protocol = "c" * 64
    rows = [
        {"root_id": "env", "role": "primary", "rng_role": "environment", "seed": 111, "status": "unused"},
        {"root_id": "pot", "role": "primary", "rng_role": "potential_outcomes", "seed": 222, "status": "unused"},
        {"root_id": "p1", "role": "primary", "rng_role": "policy", "seed": 333, "status": "unused"},
        {"root_id": "p2", "role": "primary", "rng_role": "policy", "seed": 444, "status": "unused"},
        {"root_id": "opt", "role": "primary", "rng_role": "optimizer", "seed": 555, "status": "unused"},
        {"root_id": "train", "role": "primary", "rng_role": "evaluation", "seed": 666, "status": "unused"},
        {"root_id": "select", "role": "primary", "rng_role": "evaluation", "seed": 777, "status": "unused"},
        {"root_id": "test", "role": "primary", "rng_role": "evaluation", "seed": 888, "status": "unused"},
        {"root_id": "diag", "role": "primary", "rng_role": "diagnostic", "seed": 999, "status": "unused"},
    ]
    manifest = {"classification": "frozen_confirmatory_seed_manifest",
                "manifest_id": "synthetic-v944-test", "protocol_sha256": protocol,
                "status": "frozen_unused", "roots": rows,
                "root_count": len(rows), "unique_seed_count": len({r["seed"] for r in rows})}
    payload = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    digest = hashlib.sha256(payload).hexdigest()
    manifest["manifest_sha256"] = digest
    gate = {"decision": "STAGE_2_FROZEN", "stage3_authorized": True,
            "confirmatory_seed_generation_authorized": True}
    return ManifestBoundRNGService.from_frozen_manifest(
        manifest, manifest_id=manifest["manifest_id"], approved_manifest_sha256=digest,
        expected_protocol_sha256=protocol, forbidden_seed_values=[], stage2_gate=gate)


def test_v944_bindings_persist_seed_handoff_and_audit(tmp_path):
    service = make_service()
    registry = SQLiteUInt32HandoffRegistry(tmp_path / "registry.sqlite")
    bindings = ManifestRNGBindingsV944(service, registry)
    seed, record = bindings.uint32_seed(root_id="p1", role="policy", purpose="bmps-decision-0")
    assert 0 <= seed < 2**32
    assert record["handoff_scope"] == "shared_sqlite_manifest_registry"
    audit = bindings.audit_record()
    assert audit["legacy_uint32_handoff_count"] == 1
    assert audit["collision_registry"]["registered_handoffs"] == 1


def test_v944_bindings_collision_is_rejected_before_return(tmp_path, monkeypatch):
    service = make_service()
    registry = SQLiteUInt32HandoffRegistry(tmp_path / "registry.sqlite")
    bindings = ManifestRNGBindingsV944(service, registry)

    class FakeRng:
        def integers(self, *args, **kwargs):
            return np.uint32(77)

    monkeypatch.setattr(service, "issue", lambda **kwargs: (FakeRng(), {
        "manifest_sha256": service.manifest_sha256, "root_id": kwargs["root_id"],
        "role": kwargs["role"], "purpose": kwargs["purpose"],
    }))
    bindings.uint32_seed(root_id="p1", role="policy", purpose="first")
    with pytest.raises(RuntimeError, match="collision"):
        bindings.uint32_seed(root_id="p2", role="policy", purpose="second")


def test_v944_batch_handoffs_are_all_registered_before_return(tmp_path):
    service = make_service()
    registry = SQLiteUInt32HandoffRegistry(tmp_path / "batch-registry.sqlite")
    bindings = ManifestRNGBindingsV944(service, registry)
    values, record = bindings.uint32_seeds(
        root_id="train", role="evaluation", purpose="training-batch", count=5)
    assert len(values) == len(set(values)) == 5
    assert record["seed_count"] == 5
    assert len(record["seed_batch_sha256"]) == 64
    assert registry.audit_record(manifest_sha256=service.manifest_sha256)["registered_handoffs"] == 5
    assert bindings.audit_record()["bulk_uint32_handoffs"] == [record]


def test_bmps_protocol_integrates_with_real_manifest_service_and_registry(tmp_path):
    from aether_v6.bmps_protocol import run_bmps_multi_paper_protocol

    def deterministic_episode(seed, weights, **kwargs):
        return (float(seed % 5), 0, 0)
    deterministic_episode.manifest_rng_lineage_complete = True

    service = make_service()
    registry = SQLiteUInt32HandoffRegistry(tmp_path / "bmps-registry.sqlite")
    bindings = ManifestRNGBindingsV944(service, registry)
    result = run_bmps_multi_paper_protocol(
        arms=2, cost=.01, seed=None, horizon=3, bo_iterations=2,
        train_episodes=2, selection_top_k=1, selection_episodes=2,
        test_episodes=2, mc_samples=8, initial_random=1,
        manifest_rng_bindings=bindings,
        manifest_root_ids={"optimizer": "opt", "training": "train",
                           "selection": "select", "test": "test"},
        episode_runner=deterministic_episode,
    )
    assert result["classification"] == "development_replication_not_confirmatory"
    assert result["rng_lineage"]["mode"] == "manifest_bound"
    assert result["rng_lineage"]["bindings_audit"]["service"]["issued_stream_count"] == 5
    assert result["partition_audit"]["pairwise_disjoint"] is True
    assert result["partition_audit"]["train_unique_seeds"] == 4
    # Deterministic test adapter opts out of internal feature-seed derivation;
    # registered input seeds plus optimizer handoff total nine.
    assert bindings.audit_record()["collision_registry"]["registered_handoffs"] == 9
    assert result["rng_lineage"]["gp_random_state_handoffs"][0]["handoff_scope"] == "shared_sqlite_manifest_registry"


def test_bmps_default_manifest_episode_registers_derived_feature_seeds(tmp_path):
    from aether_v6.bmps_protocol import run_bmps_multi_paper_protocol

    service=make_service()
    registry=SQLiteUInt32HandoffRegistry(tmp_path/"derived-feature.sqlite")
    bindings=ManifestRNGBindingsV944(service,registry)
    result=run_bmps_multi_paper_protocol(
        arms=2,cost=.01,seed=None,horizon=3,bo_iterations=2,
        train_episodes=1,selection_top_k=1,selection_episodes=1,
        test_episodes=1,mc_samples=128,initial_random=2,
        manifest_rng_bindings=bindings,
        manifest_root_ids={"optimizer":"opt","training":"train",
                           "selection":"select","test":"test"})
    audit=result["rng_lineage"]["bindings_audit"]
    registered=registry.audit_record(manifest_sha256=service.manifest_sha256)["registered_handoffs"]
    derived=[h for h in audit["legacy_uint32_handoffs"]
             if h.get("lineage_kind")=="derived_child_seed"]
    assert result["rng_lineage"]["mode"]=="manifest_bound"
    assert derived
    assert all(h["handoff_scope"]=="shared_sqlite_manifest_registry" for h in derived)
    assert {h["root_id"] for h in derived} <= {"train","select","test"}
    assert registered==audit["legacy_uint32_handoff_count"]
    assert any("bmps-training-episode" in h["purpose"] for h in derived)
    assert any("bmps-selection-episode" in h["purpose"] for h in derived)
    assert any("bmps-test-episode" in h["purpose"] for h in derived)


def test_bmps_rcomp_diagnostic_integrates_with_real_manifest_service(tmp_path):
    from aether_v6.bmps_rcomp_diagnostic_v923 import evaluate_candidate_gap

    service = make_service()
    registry = SQLiteUInt32HandoffRegistry(tmp_path / "rcomp-registry.sqlite")
    bindings = ManifestRNGBindingsV944(service, registry)
    result = evaluate_candidate_gap(
        episodes=8, arms=2, horizon=3, cost=.03, seed=None,
        candidate_mc_samples=128, manifest_rng_bindings=bindings,
        manifest_root_ids={"environment": "env", "potential_outcomes": "pot",
                           "exact_policy": "p1", "candidate_policy": "p2"},
    )
    assert result["classification"].startswith("development_only")
    assert result["rng_lineage"]["mode"] == "manifest_bound"
    assert result["rng_lineage"]["bindings_audit"]["service"]["issued_stream_count"] == 4
    assert result["rng_lineage"]["bindings_audit"]["legacy_uint32_handoff_count"] == 16


def test_decision_stability_registers_each_finite_width_seed(tmp_path):
    from aether_v6.bmps_decision_stability_v924 import audit_decision_stability

    registry = SQLiteUInt32HandoffRegistry(tmp_path / "stability-registry.sqlite")
    service = make_service()
    bindings = ManifestRNGBindingsV944(service, registry)
    result = audit_decision_stability(
        states=[{"name": "s", "alpha": [1, 1], "beta": [1, 1]}],
        costs=(0.01,), horizons=(2,), sample_sizes=(128,), replicates=2,
        seed=None, manifest_rng_bindings=bindings, diagnostic_root_id="diag",
    )
    assert result["rng_lineage"]["mode"] == "manifest_bound"
    assert result["rng_lineage"]["handoff_record"]["seed_count"] == 2
    assert registry.audit_record(manifest_sha256=service.manifest_sha256)["registered_handoffs"] == 2


def test_manifest_bound_paired_runner_reports_both_terminal_expectations(tmp_path):
    result = run_paired_manifest_bound_development_episode_v943(
        ManifestRNGBindingsV944(make_service(),
            SQLiteUInt32HandoffRegistry(tmp_path / "paired-registry.sqlite")),
        environment_root_id="env", potential_root_id="pot",
        bmps_policy_root_id="p1", aether_policy_root_id="p2",
        arms=2, horizon=4, cost=.01, mc_samples=128, aether_mc_samples=128,
    )
    for method in ("bmps", "aether_candidate"):
        outcome = result[method]
        assert outcome["posterior_expected_reward"] == pytest.approx(
            max(a/(a+b) for a,b in zip(outcome["posterior_alpha"], outcome["posterior_beta"])))
        assert outcome["latent_world_expected_reward"] == pytest.approx(
            outcome["latent_world_net_reward"] + outcome["cost_spent"])
        assert outcome["posterior_expected_net_reward"] == pytest.approx(
            outcome["posterior_expected_reward"] - outcome["cost_spent"])
        assert "no sampled terminal reward" in outcome["reward_semantics"]


def test_v944_bindings_drive_manifest_bound_paired_development_runner(tmp_path):
    service = make_service()
    bindings = ManifestRNGBindingsV944(
        service, SQLiteUInt32HandoffRegistry(tmp_path / "runner.sqlite"))
    out = run_paired_manifest_bound_development_episode_v943(
        bindings, environment_root_id="env", potential_root_id="pot",
        bmps_policy_root_id="p1", aether_policy_root_id="p2",
        arms=2, horizon=2, cost=0.02, mc_samples=128, aether_mc_samples=128)
    assert out["shared_world"] is True
    assert out["classification"] == "manifest_bound_development_integration_not_confirmatory"
    assert bindings.audit_record()["collision_registry"]["registered_handoffs"] >= 2


def test_v947_depth2_candidate_pairs_with_bmps_on_shared_world(tmp_path):
    from aether_v6.development_rng_manifest_v945 import (
        DevelopmentManifestBoundRNGServiceV945,
        canonical_development_manifest_sha256,
    )
    protocol = "d" * 64
    manifest = {
        "schema": "aether.synthetic-development-rng-manifest.v1",
        "classification": "development_synthetic_only",
        "execution_stage": "development",
        "manifest_id": "v947-depth2-synthetic-test",
        "protocol_sha256": protocol,
        "confirmatory_authorization": False,
        "seed_source": "caller_supplied_fixed_synthetic_values",
        "roots": [
            {"root_id": "env", "rng_role": "environment", "seed": 1011},
            {"root_id": "pot", "rng_role": "potential_outcomes", "seed": 2022},
            {"root_id": "p1", "rng_role": "policy", "seed": 3033},
        ],
    }
    service = DevelopmentManifestBoundRNGServiceV945.from_synthetic_manifest(
        manifest,
        expected_manifest_sha256=canonical_development_manifest_sha256(manifest),
        expected_protocol_sha256=protocol,
    )
    registry = SQLiteUInt32HandoffRegistry(tmp_path / "depth2-registry.sqlite")
    bindings = ManifestRNGBindingsV944(service, registry)
    out = run_paired_manifest_bound_depth2_development_episode_v947(
        bindings, environment_root_id="env", potential_root_id="pot",
        bmps_policy_root_id="p1", arms=2, horizon=3, cost=0.02,
        mc_samples=128, max_states=1000,
    )
    assert out["classification"].endswith("not_confirmatory")
    assert out["rng_lineage"]["bindings_audit"]["service"]["confirmatory_authorization"] is False
    assert out["shared_world"] is True
    assert out["shared_per_arm_potential_outcomes"] is True
    assert len(out["evaluation_world_sha256"]) == 64
    assert out["method_scope"].startswith("BMPS feature-linear policy vs local bounded Bellman")
    issued = out["rng_lineage"]["bindings_audit"]["service"]["issued_stream_count"]
    handoffs = out["rng_lineage"]["bindings_audit"]["legacy_uint32_handoff_count"]
    assert issued == handoffs + 2  # shared environment/potential roots plus each BMPS decision
    assert handoffs >= 1
    assert out["bmps"]["computations"] <= 2
    assert out["bounded_depth2_candidate"]["computations"] <= 2
    assert out["bmps"]["posterior_expected_reward"] == pytest.approx(
        max(a/(a+b) for a,b in zip(out["posterior_states"]["bmps_alpha"], out["posterior_states"]["bmps_beta"])))
    assert out["bounded_depth2_candidate"]["posterior_expected_reward"] == pytest.approx(
        max(a/(a+b) for a,b in zip(out["posterior_states"]["depth2_alpha"], out["posterior_states"]["depth2_beta"])))
    assert registry.audit_record(manifest_sha256=service.manifest_sha256)["registered_handoffs"] >= 1


def test_single_laptop_registry_path_runs_manifest_bound_depth2_episode(tmp_path):
    from aether_v6.development_rng_manifest_v945 import (
        DevelopmentManifestBoundRNGServiceV945,
        canonical_development_manifest_sha256,
    )
    from aether_v6.single_host_rng_registry_v952 import open_single_host_rng_registry
    protocol="e"*64
    manifest={"schema":"aether.synthetic-development-rng-manifest.v1",
        "classification":"development_synthetic_only","execution_stage":"development",
        "manifest_id":"single-host-path-integration-test","protocol_sha256":protocol,
        "confirmatory_authorization":False,"seed_source":"caller_supplied_fixed_synthetic_values",
        "roots":[{"root_id":"env","rng_role":"environment","seed":811},
                 {"root_id":"pot","rng_role":"potential_outcomes","seed":822},
                 {"root_id":"policy","rng_role":"policy","seed":833}]}
    mh=canonical_development_manifest_sha256(manifest)
    service=DevelopmentManifestBoundRNGServiceV945.from_synthetic_manifest(
        manifest,expected_manifest_sha256=mh,expected_protocol_sha256=protocol)
    registry=open_single_host_rng_registry(local_app_data=tmp_path)
    bindings=ManifestRNGBindingsV944(service,registry)
    out=run_paired_manifest_bound_depth2_development_episode_v947(
        bindings,environment_root_id="env",potential_root_id="pot",
        bmps_policy_root_id="policy",arms=2,horizon=3,cost=.01,mc_samples=128)
    assert out["shared_world"] and out["shared_per_arm_potential_outcomes"]
    assert Path(registry.database_path).is_relative_to(tmp_path.resolve())
    assert registry.audit_record(manifest_sha256=mh)["registered_handoffs"]>=1
