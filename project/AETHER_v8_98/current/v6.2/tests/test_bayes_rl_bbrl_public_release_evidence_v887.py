import pytest
from aether_v6.bayes_rl_bbrl_public_release_evidence_v887 import build_record, validate_record, OBSERVATIONS


def test_public_release_evidence_is_valid_but_not_a_source_pin():
    assert validate_record(build_record()) == {
        "valid": True, "release": "2.0", "release_date": "2016-02-18",
        "full_commit_sha_pinned": False, "archive_retrieved": False,
        "historical_sboss_parser_bug_recorded": True,
        "v2_0_parser_fix_verified": False, "supplement_pdfs_retrieved": 0,
    }


def test_release_page_records_2_0_date_and_unpinned_sha():
    release = OBSERVATIONS["release"]
    assert release["version"] == "2.0"
    assert release["release_date_label"] == "2016-02-18"
    assert release["full_commit_sha"] is None
    assert release["release_is_pinned_to_full_commit_sha"] is False


def test_v1_4_bug_is_historical_evidence_not_v2_0_source_verification():
    ch = OBSERVATIONS["changelog"]
    assert "--delta" in ch["v1_4_sboss_parser_bug_fix"]
    assert "--C" in ch["v1_4_sboss_parser_bug_fix"]
    assert ch["v2_0_delta_parser_correctness_verified"] is False


def test_repository_metadata_does_not_claim_archive_or_license_bytes():
    obs = OBSERVATIONS["repository"]
    assert obs["license_label_observed"] == "GPL-2.0"
    assert "CMakeLists.txt" in obs["top_level_entries_observed"]
    assert OBSERVATIONS["release"]["archive_bytes_retrieved"] is False


def test_supplement_pdf_bytes_remain_unretrieved():
    supp = OBSERVATIONS["supplement_access"]
    assert not supp["s1_pdf_bytes_retrieved"]
    assert not supp["s2_pdf_bytes_retrieved"]
    assert not supp["s3_pdf_bytes_retrieved"]


def test_validator_rejects_invented_commit_pin():
    record = build_record()
    record["observations"]["release"]["full_commit_sha"] = "a" * 40
    with pytest.raises(ValueError):
        validate_record(record)


def test_validator_rejects_claim_that_2_0_parser_is_verified():
    record = build_record()
    record["observations"]["changelog"]["v2_0_delta_parser_correctness_verified"] = True
    with pytest.raises(ValueError):
        validate_record(record)


def test_validator_rejects_fabricated_supplement_retrieval():
    record = build_record()
    record["observations"]["supplement_access"]["s3_pdf_bytes_retrieved"] = True
    with pytest.raises(ValueError):
        validate_record(record)
