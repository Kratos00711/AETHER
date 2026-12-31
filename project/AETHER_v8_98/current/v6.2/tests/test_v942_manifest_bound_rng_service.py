import copy
import hashlib
import json
import pytest

from aether_v6.rng_manifest_service_v942 import ManifestBoundRNGService
from aether_v6.confirmatory_manifest_guard_v938 import ManifestValidationError


def _fixture():
    protocol_hash = "a" * 64
    manifest = {
        "classification": "frozen_confirmatory_seed_manifest",
        "manifest_id": "synthetic-test-only",
        "protocol_sha256": protocol_hash,
        "status": "frozen_unused",
        "roots": [
            {"root_id": "env-1", "role": "primary", "rng_role": "environment", "seed": 101, "status": "unused"},
            {"root_id": "opt-1", "role": "primary", "rng_role": "optimizer", "seed": 202, "status": "unused"},
            {"root_id": "boot-1", "role": "reserve", "rng_role": "bootstrap", "seed": 303, "status": "unused"},
        ],
        "root_count": 3,
        "unique_seed_count": 3,
    }
    payload = dict(manifest)
    manifest_hash = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    manifest["manifest_sha256"] = manifest_hash
    gate = {
        "decision": "STAGE_2_FROZEN",
        "stage3_authorized": True,
        "confirmatory_seed_generation_authorized": True,
    }
    service = ManifestBoundRNGService.from_frozen_manifest(
        manifest, manifest_id=manifest["manifest_id"],
        approved_manifest_sha256=manifest_hash,
        expected_protocol_sha256=protocol_hash,
        forbidden_seed_values=[999], stage2_gate=gate,
    )
    return service, manifest, gate, manifest_hash, protocol_hash


def test_manifest_service_issues_role_scoped_reproducible_child_streams():
    service, *_ = _fixture()
    rng, record = service.issue(root_id="env-1", role="environment", purpose="latent-world")
    assert record["spawn_key"] == [0]
    assert record["manifest_id"] == "synthetic-test-only"
    assert len(rng.integers(0, 2**31, size=5)) == 5
    assert service.audit_record()["issued_stream_count"] == 1


def test_manifest_service_rejects_role_mismatch_and_unknown_root():
    service, *_ = _fixture()
    with pytest.raises(ValueError, match="role"):
        service.issue(root_id="env-1", role="optimizer", purpose="wrong-role")
    with pytest.raises(KeyError, match="root_id"):
        service.issue(root_id="missing", role="environment", purpose="missing")


def test_manifest_service_rejects_duplicate_purpose():
    service, *_ = _fixture()
    service.issue(root_id="opt-1", role="optimizer", purpose="fit-gp")
    with pytest.raises(RuntimeError, match="already issued"):
        service.issue(root_id="opt-1", role="optimizer", purpose="fit-gp")


def test_manifest_service_rejects_open_stage2_gate():
    _, manifest, _, manifest_hash, protocol_hash = _fixture()
    with pytest.raises(ManifestValidationError, match="not frozen"):
        ManifestBoundRNGService.from_frozen_manifest(
            manifest, manifest_id=manifest["manifest_id"],
            approved_manifest_sha256=manifest_hash,
            expected_protocol_sha256=protocol_hash,
            forbidden_seed_values=[], stage2_gate={"decision": "OPEN"},
        )


def test_manifest_service_rejects_hash_or_forbidden_seed_mismatch():
    _, manifest, gate, manifest_hash, protocol_hash = _fixture()
    bad = copy.deepcopy(manifest)
    bad["roots"][0]["seed"] = 404
    with pytest.raises(ManifestValidationError, match="hash"):
        ManifestBoundRNGService.from_frozen_manifest(
            bad, manifest_id=manifest["manifest_id"],
            approved_manifest_sha256=manifest_hash,
            expected_protocol_sha256=protocol_hash,
            forbidden_seed_values=[], stage2_gate=gate,
        )
    with pytest.raises(ManifestValidationError, match="overlaps"):
        ManifestBoundRNGService.from_frozen_manifest(
            manifest, manifest_id=manifest["manifest_id"],
            approved_manifest_sha256=manifest_hash,
            expected_protocol_sha256=protocol_hash,
            forbidden_seed_values=[202], stage2_gate=gate,
        )


def test_manifest_service_rejects_undeclared_rng_role():
    _, manifest, gate, manifest_hash, protocol_hash = _fixture()
    bad = copy.deepcopy(manifest)
    bad["roots"][0]["rng_role"] = "mystery_stream"
    payload = {k: v for k, v in bad.items() if k != "manifest_sha256"}
    new_hash = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    bad["manifest_sha256"] = new_hash
    with pytest.raises(ManifestValidationError, match="Unsupported RNG role"):
        ManifestBoundRNGService.from_frozen_manifest(
            bad, manifest_id=bad["manifest_id"],
            approved_manifest_sha256=new_hash,
            expected_protocol_sha256=protocol_hash,
            forbidden_seed_values=[], stage2_gate=gate,
        )
