import hashlib, json
import pytest

from aether_v6.rng_manifest_service_v942 import ManifestBoundRNGService
from aether_v6.rng_manifest_integration_v943 import (
    ManifestRNGBindings, issue_optimizer_rng, issue_bootstrap_rng,
    issue_diagnostic_rng, issue_evaluation_rng,
)
from aether_v6.bmps_paired_resource_runner_v943 import run_paired_manifest_bound_development_episode_v943


def make_bindings():
    protocol = "b" * 64
    roles = ["environment", "potential_outcomes", "policy", "policy", "optimizer", "bootstrap", "diagnostic", "evaluation"]
    rows = []
    for i, role in enumerate(roles):
        rows.append({"root_id": f"r{i}", "role": "primary", "rng_role": role,
                     "seed": 1000+i, "status": "unused"})
    manifest = {"classification": "frozen_confirmatory_seed_manifest",
                "manifest_id": "synthetic-v943-test", "protocol_sha256": protocol,
                "status": "frozen_unused", "roots": rows,
                "root_count": len(rows), "unique_seed_count": len(rows)}
    payload = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    digest = hashlib.sha256(payload).hexdigest(); manifest["manifest_sha256"] = digest
    gate = {"decision": "STAGE_2_FROZEN", "stage3_authorized": True,
            "confirmatory_seed_generation_authorized": True}
    service = ManifestBoundRNGService.from_frozen_manifest(
        manifest, manifest_id=manifest["manifest_id"], approved_manifest_sha256=digest,
        expected_protocol_sha256=protocol, forbidden_seed_values=[999999], stage2_gate=gate)
    return ManifestRNGBindings(service)


def test_component_role_adapters_issue_distinct_streams():
    b = make_bindings()
    funcs = [(issue_optimizer_rng, "r4", "optimizer"),
             (issue_bootstrap_rng, "r5", "bootstrap"),
             (issue_diagnostic_rng, "r6", "diagnostic"),
             (issue_evaluation_rng, "r7", "evaluation")]
    values = []
    for fn, rid, _ in funcs:
        rng, record = fn(b, rid, f"purpose-{rid}")
        values.append(float(rng.random()))
        assert record["root_id"] == rid
    assert len(set(values)) == len(values)


def test_manifest_bound_paired_runner_uses_declared_roles_and_shared_world():
    b = make_bindings()
    out = run_paired_manifest_bound_development_episode_v943(
        b, environment_root_id="r0", potential_root_id="r1",
        bmps_policy_root_id="r2", aether_policy_root_id="r3",
        arms=2, horizon=2, cost=0.02, mc_samples=128, aether_mc_samples=128)
    assert out["shared_world"] and out["shared_per_arm_potential_outcomes"]
    assert out["classification"] == "manifest_bound_development_integration_not_confirmatory"
    assert out["rng_manifest"]["service_audit"]["service"]["issued_stream_count"] >= 4
    assert out["resource_records"]["bmps_multi_episode"]["algorithm_seed"] is None


def test_uint32_handoff_registry_rejects_duplicate_seed(monkeypatch):
    b = make_bindings()
    class FakeRng:
        def integers(self, *args, **kwargs): return 7
    monkeypatch.setattr(b, "generator", lambda **kwargs: (FakeRng(), {"root_id": kwargs["root_id"]}))
    b.uint32_seed(root_id="x", role="policy", purpose="one")
    with pytest.raises(RuntimeError, match="collision"):
        b.uint32_seed(root_id="y", role="policy", purpose="two")


def test_runner_rejects_bad_configuration_before_stream_issue():
    b = make_bindings()
    with pytest.raises(ValueError, match="arms"):
        run_paired_manifest_bound_development_episode_v943(
            b, environment_root_id="r0", potential_root_id="r1",
            bmps_policy_root_id="r2", aether_policy_root_id="r3", arms=1)
    assert b.service.audit_record()["issued_stream_count"] == 0
