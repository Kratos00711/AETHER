import copy
import pytest

from aether_v6.bayes_rl_bbrl_release_pin_v888 import (
    COMMIT_URL, FULL_SHA, SHORT_SHA, build_record, validate_record,
)


def test_release_link_resolves_to_full_sha_but_not_a_source_archive():
    result = validate_record(build_record())
    assert result == {
        "valid": True,
        "release": "2.0",
        "release_date": "2016-02-18",
        "release_linked_commit_sha_observed": FULL_SHA,
        "tag_ref_target_independently_verified": False,
        "source_archive_retrieved": False,
        "source_admission": "BLOCKED",
        "supplement_pdfs_retrieved": 0,
        "native_parser_verified": False,
    }
    assert FULL_SHA.startswith(SHORT_SHA)
    assert COMMIT_URL.endswith(FULL_SHA)


def test_commit_permalink_has_exactly_40_hex_characters():
    assert len(FULL_SHA) == 40
    assert all(ch in "0123456789abcdef" for ch in FULL_SHA)


def test_validator_rejects_a_different_but_well_formed_sha():
    record = build_record()
    record["observations"]["repository"]["full_sha_in_commit_permalink"] = "a" * 40
    with pytest.raises(ValueError, match="observations altered"):
        validate_record(record)


def test_validator_rejects_bad_sha_length():
    record = build_record()
    record["observations"]["repository"]["full_sha_in_commit_permalink"] = FULL_SHA[:-1]
    with pytest.raises(ValueError):
        validate_record(record)


def test_validator_rejects_tag_target_overclaim():
    record = build_record()
    record["observations"]["repository"]["tag_ref_object_or_api_target_verified"] = True
    with pytest.raises(ValueError):
        validate_record(record)


def test_validator_rejects_archive_or_source_admission_overclaim():
    record = build_record()
    record["observations"]["source_retrieval"]["commit_archive_retrieved"] = True
    with pytest.raises(ValueError):
        validate_record(record)

    record = build_record()
    record["observations"]["admission"]["immutable_source_snapshot_admitted"] = True
    with pytest.raises(ValueError):
        validate_record(record)


def test_validator_rejects_fabricated_supplement_or_s3_formula_retrieval():
    record = build_record()
    record["observations"]["supplement_retrieval"]["s3_pdf_bytes_retrieved"] = True
    with pytest.raises(ValueError):
        validate_record(record)

    record = build_record()
    record["observations"]["admission"]["historical_s3_test_formula_verified"] = True
    with pytest.raises(ValueError):
        validate_record(record)


def test_validator_rejects_any_untracked_mutation():
    record = copy.deepcopy(build_record())
    record["observations"]["admission"]["aether_protocol_equivalence_claimed"] = True
    with pytest.raises(ValueError):
        validate_record(record)
