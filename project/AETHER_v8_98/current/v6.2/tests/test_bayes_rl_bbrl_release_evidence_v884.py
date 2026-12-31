import pytest
from aether_v6.bayes_rl_bbrl_release_evidence_v884 import build_record, validate_record

def test_records_release_tag_and_abbreviated_commit_only():
    r=build_record()
    assert r["release_tag"] == "2.0"
    assert r["release_commit_abbreviation"] == "5bc9913"
    assert r["full_commit_sha_verified"] is False
    assert validate_record(r)["source_verified"] is False

def test_does_not_claim_source_or_native_parser_inspection():
    r=build_record()
    assert r["source_archive_retrieved"] is False
    assert r["sboss_parser_source_inspected"] is False
    assert r["native_parser_test_performed"] is False

def test_keeps_supplementary_material_uninspected():
    assert build_record()["s2_s3_downloaded_or_inspected"] is False

def test_historical_protocol_has_one_trajectory_per_mdp():
    r=build_record()
    assert r["historical_protocol"]["trajectories_per_sampled_mdp"] == 1
    assert r["historical_protocol"]["agent_receives_explicit_computation_budget"] is False

def test_rejects_false_full_sha_claim():
    r=build_record(); r["full_commit_sha_verified"] = True
    with pytest.raises(ValueError): validate_record(r)

def test_rejects_source_inspection_overclaim():
    r=build_record(); r["sboss_parser_source_inspected"] = True
    with pytest.raises(ValueError): validate_record(r)

def test_rejects_aether_protocol_equivalence_claim():
    r=build_record(); r["aether_protocol_equivalence_claimed"] = True
    with pytest.raises(ValueError): validate_record(r)

def test_rejects_missing_one_trajectory_boundary():
    r=build_record(); r["historical_protocol"]["trajectories_per_sampled_mdp"] = 2
    with pytest.raises(ValueError): validate_record(r)
