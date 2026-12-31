import pytest
from aether_v6.bayes_rl_bbrl_public_evidence_v883 import (
    build_public_evidence_record, validate_public_evidence_record,
)

def test_records_historical_sboss_parser_bug():
    r=build_public_evidence_record()
    assert r["facts"]["changelog_v1_4_records_sboss_delta_parser_bugfix"]
    assert "--C" in r["facts"]["v1_4_bug_description"]
    assert "--delta" in r["facts"]["v1_4_bug_description"]

def test_does_not_claim_current_parser_verified():
    r=build_public_evidence_record()
    assert r["interpretation"]["current_release_parser_fix_verified_in_source"] is False
    assert validate_public_evidence_record(r)["native_parser_verified"] is False

def test_landing_page_evidence_is_unpinned():
    r=build_public_evidence_record()
    assert r["commit_pinned"] is False
    assert r["interpretation"]["exact_v2_0_commit_verified"] is False

def test_does_not_claim_cmake_or_license_bytes():
    i=build_public_evidence_record()["interpretation"]
    assert i["cmake_graph_inspected"] is False
    assert i["license_bytes_verified"] is False

def test_does_not_claim_native_build_or_parity():
    i=build_public_evidence_record()["interpretation"]
    assert i["native_build_performed"] is False
    assert i["algorithm_parity_established"] is False

def test_rejects_commit_pinned_overclaim():
    r=build_public_evidence_record(); r["commit_pinned"]=True
    with pytest.raises(ValueError): validate_public_evidence_record(r)

def test_rejects_current_parser_overclaim():
    r=build_public_evidence_record(); r["interpretation"]["current_release_parser_fix_verified_in_source"]=True
    with pytest.raises(ValueError): validate_public_evidence_record(r)

def test_rejects_missing_historical_finding():
    r=build_public_evidence_record(); r["facts"]["changelog_v1_4_records_sboss_delta_parser_bugfix"]=False
    with pytest.raises(ValueError): validate_public_evidence_record(r)
