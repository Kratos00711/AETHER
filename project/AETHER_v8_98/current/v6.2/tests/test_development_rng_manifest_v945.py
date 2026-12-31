import copy

import pytest

from aether_v6.development_rng_manifest_v945 import (
    DevelopmentManifestBoundRNGServiceV945,
    canonical_development_manifest_sha256,
)


PROTOCOL_SHA = "a" * 64


def _manifest():
    return {
        "schema": "aether.synthetic-development-rng-manifest.v1",
        "classification": "development_synthetic_only",
        "execution_stage": "development",
        "manifest_id": "synthetic-bmps-v945",
        "protocol_sha256": PROTOCOL_SHA,
        "confirmatory_authorization": False,
        "seed_source": "caller_supplied_fixed_synthetic_values",
        "roots": [
            {"root_id": "optimizer-root", "rng_role": "optimizer", "seed": 101},
            {"root_id": "training-root", "rng_role": "evaluation", "seed": 202},
            {"root_id": "selection-root", "rng_role": "evaluation", "seed": 303},
            {"root_id": "test-root", "rng_role": "evaluation", "seed": 404},
        ],
    }


def _service(manifest=None):
    manifest = manifest or _manifest()
    return DevelopmentManifestBoundRNGServiceV945.from_synthetic_manifest(
        manifest,
        expected_manifest_sha256=canonical_development_manifest_sha256(manifest),
        expected_protocol_sha256=PROTOCOL_SHA,
    )


def test_synthetic_manifest_service_replays_named_child_streams():
    first = _service()
    second = _service()
    rng_a, record_a = first.issue(
        root_id="optimizer-root", role="optimizer", purpose="gp-fit-0"
    )
    rng_b, record_b = second.issue(
        root_id="optimizer-root", role="optimizer", purpose="gp-fit-0"
    )

    assert rng_a.integers(0, 2**32, size=8).tolist() == rng_b.integers(0, 2**32, size=8).tolist()
    assert record_a["manifest_sha256"] == record_b["manifest_sha256"]
    assert record_a["spawn_key"] == record_b["spawn_key"] == [0]
    assert record_a["classification"] == "development_synthetic_only"
    assert first.audit_record()["confirmatory_authorization"] is False


def test_synthetic_manifest_service_rejects_purpose_reuse_and_role_mismatch():
    service = _service()
    service.issue(root_id="optimizer-root", role="optimizer", purpose="fit-gp")
    with pytest.raises(RuntimeError, match="already issued"):
        service.issue(root_id="optimizer-root", role="optimizer", purpose="fit-gp")
    with pytest.raises(ValueError, match="role does not match"):
        service.issue(root_id="optimizer-root", role="evaluation", purpose="wrong-role")


def test_synthetic_manifest_service_rejects_confirmatory_or_tampered_manifest():
    manifest = _manifest()
    manifest["confirmatory_authorization"] = True
    with pytest.raises(ValueError, match="cannot authorize confirmatory"):
        _service(manifest)

    manifest = _manifest()
    digest = canonical_development_manifest_sha256(manifest)
    changed = copy.deepcopy(manifest)
    changed["roots"][0]["seed"] = 102
    with pytest.raises(ValueError, match="content hash mismatch"):
        DevelopmentManifestBoundRNGServiceV945.from_synthetic_manifest(
            changed, expected_manifest_sha256=digest,
            expected_protocol_sha256=PROTOCOL_SHA,
        )


def test_synthetic_manifest_service_rejects_duplicate_root_seed_values():
    manifest = _manifest()
    manifest["roots"][1]["seed"] = manifest["roots"][0]["seed"]
    with pytest.raises(ValueError, match="must be unique across roles"):
        _service(manifest)
