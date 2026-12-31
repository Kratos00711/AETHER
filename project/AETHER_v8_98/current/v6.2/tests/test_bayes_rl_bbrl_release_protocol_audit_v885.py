import pytest
from aether_v6.bayes_rl_bbrl_release_protocol_audit_v885 import (
    ABBREVIATED_COMMIT, HISTORICAL_PROTOCOL, REQUIRED_SOURCE_ARTIFACTS,
    SBOSS_SENTINEL_CASES, build_audit_record, validate_audit_record,
    validate_source_admission,
)


def test_checkpoint_record_is_valid_and_fail_closed():
    result = validate_audit_record(build_audit_record())
    assert result == {"valid": True, "source_archive_verified": False,
                     "supplements_verified": False, "native_parser_verified": False,
                     "protocols_conflated": False, "research_gates_changed": False}


def test_release_tag_and_abbreviated_commit_are_not_full_sha():
    r = build_audit_record()
    assert r["candidate_release"]["tag"] == "2.0"
    assert r["candidate_release"]["observed_abbreviated_commit"] == ABBREVIATED_COMMIT
    assert r["candidate_release"]["full_commit_sha"] is None


def test_retrieval_failure_is_explicit_for_all_four_artifacts():
    s = build_audit_record()["retrieval_status"]
    for k in ("github_tag_archive_bytes_retrieved", "github_api_tag_resolution_retrieved",
              "plos_s2_pdf_bytes_retrieved", "plos_s3_pdf_bytes_retrieved"):
        assert s[k] is False


@pytest.mark.parametrize("key", ["github_tag_archive_bytes_retrieved",
    "github_api_tag_resolution_retrieved", "plos_s2_pdf_bytes_retrieved",
    "plos_s3_pdf_bytes_retrieved"])
def test_rejects_unverified_retrieval_claim(key):
    r = build_audit_record(); r["retrieval_status"][key] = True
    with pytest.raises(ValueError): validate_audit_record(r)


@pytest.mark.parametrize("key", ["sboss_parser_source_inspected", "delta_option_registration_verified",
    "C_option_registration_verified", "parser_default_values_verified", "cmake_graph_inspected",
    "license_bytes_verified", "native_build_performed", "native_parser_sentinel_test_performed"])
def test_rejects_source_or_native_overclaim(key):
    r = build_audit_record(); r["source_inspection"][key] = True
    with pytest.raises(ValueError): validate_audit_record(r)


def test_historical_protocol_is_preserved_exactly():
    assert build_audit_record()["historical_protocol"] == HISTORICAL_PROTOCOL
    assert HISTORICAL_PROTOCOL["trajectories_per_sampled_mdp"] == 1
    assert HISTORICAL_PROTOCOL["explicit_agent_computation_budget"] is False


def test_aether_protocol_is_explicitly_non_equivalent():
    p = build_audit_record()["aether_prospective_protocol"]
    assert p["matched_information_budget"] and p["matched_computation_budget"]
    assert p["wall_clock_constraints_explicit"]
    assert p["historical_bbrl_equivalence_claimed"] is False


def test_sboss_sentinel_cases_use_distinct_values():
    assert len(SBOSS_SENTINEL_CASES) == 3
    assert SBOSS_SENTINEL_CASES[0]["delta"] != SBOSS_SENTINEL_CASES[0]["C"]
    assert SBOSS_SENTINEL_CASES[1]["delta"] != SBOSS_SENTINEL_CASES[1]["C"]
    assert SBOSS_SENTINEL_CASES[2]["delta"] != SBOSS_SENTINEL_CASES[2]["C"]
    assert {x["case_id"] for x in SBOSS_SENTINEL_CASES} == {"delta_only", "C_only", "both_distinct"}


def test_rejects_protocol_conflation_and_gate_promotion():
    r = build_audit_record(); r["aether_prospective_protocol"]["historical_bbrl_equivalence_claimed"] = True
    with pytest.raises(ValueError): validate_audit_record(r)
    r = build_audit_record(); r["research_gates_changed"] = True
    with pytest.raises(ValueError): validate_audit_record(r)


def test_source_admission_rejects_incomplete_identity_and_missing_supplements():
    r = validate_source_admission(release_tag="2.0", full_commit_sha="5bc9913",
        archive_sha256="", tree_sha256="", sboss_source_path="", cmake_path="",
        license_sha256="", s2_sha256=None, s3_sha256=None)
    assert not r["admitted"]
    assert len(r["errors"]) >= 8
    assert r["metadata_shape_only"] is True
    assert r["native_build_authorized_by_this_function"] is False


def test_source_admission_accepts_complete_metadata_shape_only():
    h = "a" * 64
    r = validate_source_admission(release_tag="2.0", full_commit_sha="b" * 40,
        archive_sha256=h, tree_sha256="c" * 64,
        sboss_source_path="src/SBOSSAgent.cpp", cmake_path="CMakeLists.txt",
        license_sha256="d" * 64, s2_sha256="e" * 64, s3_sha256="f" * 64)
    assert r["admitted"] is True
    assert r["metadata_shape_only"] is True
    assert r["native_build_authorized_by_this_function"] is False


def test_required_source_inventory_is_complete_and_unique():
    assert len(REQUIRED_SOURCE_ARTIFACTS) == len(set(REQUIRED_SOURCE_ARTIFACTS))
    assert {"full_commit_sha", "commit_pinned_source_archive", "sboss_parser_source_path",
            "native_parser_sentinel_log"}.issubset(REQUIRED_SOURCE_ARTIFACTS)
