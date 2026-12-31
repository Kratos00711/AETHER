import copy
import pytest
from aether_v6.confirmatory_manifest_guard_v938 import (
    ManifestValidationError, canonical_sha256, validate_frozen_confirmatory_manifest,
)


def fixture():
    m = {
        "classification": "frozen_confirmatory_seed_manifest",
        "manifest_id": "fixture-only-not-for-execution",
        "protocol_sha256": "p" * 64,
        "status": "frozen_unused",
        "roots": [
            {"root_id": "r1", "role": "primary", "seed": 10101, "status": "unused"},
            {"root_id": "r2", "role": "reserve", "seed": 20202, "status": "unused"},
        ],
        "root_count": 2,
        "unique_seed_count": 2,
    }
    m["manifest_sha256"] = canonical_sha256(m)
    gate = {"decision": "STAGE_2_FROZEN", "stage3_authorized": True,
            "confirmatory_seed_generation_authorized": True}
    return m, gate


def validate(m, gate, **kw):
    return validate_frozen_confirmatory_manifest(
        m, manifest_id="fixture-only-not-for-execution",
        approved_manifest_sha256=m["manifest_sha256"],
        expected_protocol_sha256="p" * 64,
        forbidden_seed_values={30303}, stage2_gate=gate, **kw)


def test_accepts_only_frozen_unused_manifest_fixture():
    m, g = fixture()
    assert len(validate(m, g)) == 2

@pytest.mark.parametrize("mutator", [
    lambda m: m.update(status="consumed"),
    lambda m: m.update(protocol_sha256="wrong"),
    lambda m: m["roots"].append(dict(m["roots"][0])),
    lambda m: m["roots"][0].update(seed=30303),
    lambda m: m["roots"][0].update(status="used"),
    lambda m: m.update(root_count=99),
])
def test_rejects_manifest_integrity_or_provenance_failures(mutator):
    m, g = fixture(); mutator(m)
    # Deliberately retain stale embedded/approved hash: tampering must fail.
    with pytest.raises(ManifestValidationError): validate(m, g)


def test_rejects_unfrozen_stage2_gate_before_manifest_use():
    m, g = fixture(); g["decision"] = "STAGE_2_BLOCKED"
    with pytest.raises(ManifestValidationError, match="Stage 2 gate"):
        validate(m, g)


def test_rejects_stage3_not_authorized():
    m, g = fixture(); g["stage3_authorized"] = False
    with pytest.raises(ManifestValidationError, match="Stage 3"):
        validate(m, g)


def test_rejects_manifest_id_mismatch():
    m, g = fixture()
    with pytest.raises(ManifestValidationError, match="Manifest ID"):
        validate_frozen_confirmatory_manifest(m, manifest_id="other",
            approved_manifest_sha256=m["manifest_sha256"], expected_protocol_sha256="p"*64,
            forbidden_seed_values=set(), stage2_gate=g)

def test_rejects_forbidden_seed_after_valid_rehash():
    m, g = fixture()
    m["roots"][0]["seed"] = 30303
    m.pop("manifest_sha256")
    m["manifest_sha256"] = canonical_sha256(m)
    with pytest.raises(ManifestValidationError, match="overlaps a forbidden"):
        validate(m, g)


def test_rejects_duplicate_seed_after_valid_rehash():
    m, g = fixture()
    m["roots"][1]["seed"] = m["roots"][0]["seed"]
    m.pop("manifest_sha256")
    m["manifest_sha256"] = canonical_sha256(m)
    m["unique_seed_count"] = 1
    m.pop("manifest_sha256")
    m["manifest_sha256"] = canonical_sha256(m)
    with pytest.raises(ManifestValidationError, match="Duplicate seed"):
        validate(m, g)
