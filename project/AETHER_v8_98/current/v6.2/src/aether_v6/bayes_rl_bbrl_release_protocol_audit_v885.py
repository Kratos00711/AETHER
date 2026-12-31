"""Consolidated BBRL release-identity, protocol, and parser-verification contract (v8.85).

This module deliberately distinguishes public metadata from source-backed facts.
It is an admission contract and test oracle, not evidence that upstream source was
retrieved or that native BBRL behavior has been reproduced.
"""
from __future__ import annotations

import re
from typing import Any

SCHEMA = "aether.bbrl.release_protocol_audit.v885"
REPOSITORY = "https://github.com/mcastron/BBRL"
RELEASE_TAG = "2.0"
ABBREVIATED_COMMIT = "5bc9913"
FULL_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")

# The only supported source-derived historical protocol facts carried forward.
HISTORICAL_PROTOCOL = {
    "evaluation_units": "sampled MDPs from a test distribution",
    "trajectories_per_sampled_mdp": 1,
    "offline_and_online_time_reported_separately": True,
    "explicit_agent_computation_budget": False,
    "protocol_role": "retrospective BBRL reproduction",
}

# These are test requirements for a future source-backed SBOSS adapter, not
# claims about the unavailable upstream implementation.
SBOSS_SENTINEL_CASES = (
    {"case_id": "delta_only", "delta": 0.17, "C": 3.0,
     "expected_changed_field": "delta", "expected_unchanged_field": "C"},
    {"case_id": "C_only", "delta": 0.23, "C": 7.0,
     "expected_changed_field": "C", "expected_unchanged_field": "delta"},
    {"case_id": "both_distinct", "delta": 0.11, "C": 9.0,
     "expected_changed_field": "both", "expected_unchanged_field": None},
)

REQUIRED_SOURCE_ARTIFACTS = (
    "release_tag_resolution",
    "full_commit_sha",
    "commit_pinned_source_archive",
    "archive_sha256",
    "extracted_tree_manifest",
    "sboss_parser_source_path",
    "cmake_configuration",
    "license_file_bytes",
    "native_build_log",
    "native_parser_sentinel_log",
)
REQUIRED_SUPPLEMENTS = ("S2", "S3")


def build_audit_record() -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "repository": REPOSITORY,
        "candidate_release": {
            "tag": RELEASE_TAG,
            "observed_abbreviated_commit": ABBREVIATED_COMMIT,
            "full_commit_sha": None,
            "tag_object_sha": None,
            "tag_signature_verified": False,
            "source_archive_url": None,
            "source_archive_sha256": None,
            "source_tree_sha256": None,
        },
        "retrieval_status": {
            "runtime_dns_resolution": "failed_temporary_name_resolution",
            "github_tag_archive_bytes_retrieved": False,
            "github_api_tag_resolution_retrieved": False,
            "plos_s2_pdf_bytes_retrieved": False,
            "plos_s3_pdf_bytes_retrieved": False,
            "web_page_metadata_available": True,
        },
        "source_inspection": {
            "sboss_parser_source_inspected": False,
            "delta_option_registration_verified": False,
            "C_option_registration_verified": False,
            "parser_default_values_verified": False,
            "cmake_graph_inspected": False,
            "license_bytes_verified": False,
            "native_build_performed": False,
            "native_parser_sentinel_test_performed": False,
        },
        "historical_protocol": dict(HISTORICAL_PROTOCOL),
        "aether_prospective_protocol": {
            "matched_information_budget": True,
            "matched_computation_budget": True,
            "wall_clock_constraints_explicit": True,
            "historical_bbrl_equivalence_claimed": False,
        },
        "sboss_parser_test_contract": {
            "historical_bug_report": "v1.4 changelog states --delta was parsed using --C",
            "sentinel_cases": [dict(x) for x in SBOSS_SENTINEL_CASES],
            "native_test_status": "not_run_source_unavailable",
        },
        "required_source_artifacts": list(REQUIRED_SOURCE_ARTIFACTS),
        "required_supplements": list(REQUIRED_SUPPLEMENTS),
        "research_gates_changed": False,
        "confirmatory_experiments_authorized": False,
    }


def validate_audit_record(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict) or record.get("schema") != SCHEMA:
        raise ValueError("invalid v8.85 audit schema")
    release = record.get("candidate_release")
    if not isinstance(release, dict) or release.get("tag") != RELEASE_TAG:
        raise ValueError("candidate release identity mismatch")
    if release.get("observed_abbreviated_commit") != ABBREVIATED_COMMIT:
        raise ValueError("observed abbreviated commit mismatch")
    full_sha = release.get("full_commit_sha")
    if full_sha is not None and not FULL_SHA_RE.fullmatch(full_sha):
        raise ValueError("full commit SHA must be exactly 40 lowercase hexadecimal characters")
    for key in ("source_archive_sha256", "source_tree_sha256"):
        value = release.get(key)
        if value is not None and not SHA256_RE.fullmatch(value):
            raise ValueError(f"{key} must be a lowercase SHA-256 digest")
    retrieval = record.get("retrieval_status")
    source = record.get("source_inspection")
    if not isinstance(retrieval, dict) or not isinstance(source, dict):
        raise ValueError("retrieval_status and source_inspection must be objects")
    # This checkpoint has no source archive or supplement bytes. Fail closed if
    # an edit attempts to silently convert a planned task into completed work.
    for key in ("github_tag_archive_bytes_retrieved", "github_api_tag_resolution_retrieved",
                "plos_s2_pdf_bytes_retrieved", "plos_s3_pdf_bytes_retrieved"):
        if retrieval.get(key) is not False:
            raise ValueError(f"unsupported retrieval claim: {key}")
    for key in ("sboss_parser_source_inspected", "delta_option_registration_verified",
                "C_option_registration_verified", "parser_default_values_verified",
                "cmake_graph_inspected", "license_bytes_verified", "native_build_performed",
                "native_parser_sentinel_test_performed"):
        if source.get(key) is not False:
            raise ValueError(f"unsupported source/native claim: {key}")
    historical = record.get("historical_protocol")
    if historical != HISTORICAL_PROTOCOL:
        raise ValueError("historical BBRL protocol boundary must remain unchanged")
    prospective = record.get("aether_prospective_protocol")
    if not isinstance(prospective, dict) or prospective.get("historical_bbrl_equivalence_claimed") is not False:
        raise ValueError("AETHER prospective protocol must not be conflated with BBRL retrospective protocol")
    if record.get("research_gates_changed") is not False:
        raise ValueError("v8.85 is not authorized to change research gates")
    if record.get("confirmatory_experiments_authorized") is not False:
        raise ValueError("v8.85 does not authorize confirmatory experiments")
    contract = record.get("sboss_parser_test_contract")
    if not isinstance(contract, dict) or contract.get("sentinel_cases") != [dict(x) for x in SBOSS_SENTINEL_CASES]:
        raise ValueError("SBOSS sentinel test contract missing or altered")
    return {
        "valid": True,
        "source_archive_verified": False,
        "supplements_verified": False,
        "native_parser_verified": False,
        "protocols_conflated": False,
        "research_gates_changed": False,
    }


def validate_source_admission(*, release_tag: str, full_commit_sha: str,
                              archive_sha256: str, tree_sha256: str,
                              sboss_source_path: str, cmake_path: str,
                              license_sha256: str, s2_sha256: str | None,
                              s3_sha256: str | None) -> dict[str, Any]:
    """Validate identity completeness before a future native build is admitted.

    This function validates metadata shape only. Callers must separately prove
    that hashes were computed from the actual retrieved bytes and bind those
    bytes to the source archive and extracted tree.
    """
    errors = []
    if release_tag != RELEASE_TAG:
        errors.append("release tag must be exactly 2.0")
    if not FULL_SHA_RE.fullmatch(full_commit_sha or ""):
        errors.append("full commit SHA missing or malformed")
    for name, value in (("archive_sha256", archive_sha256), ("tree_sha256", tree_sha256),
                        ("license_sha256", license_sha256)):
        if not SHA256_RE.fullmatch(value or ""):
            errors.append(f"{name} missing or malformed")
    if not sboss_source_path or not sboss_source_path.endswith((".cpp", ".cc", ".cxx", ".h", ".hpp")):
        errors.append("SBOSS parser source path missing or not a C++ source/header")
    if not cmake_path or not cmake_path.endswith("CMakeLists.txt"):
        errors.append("CMakeLists.txt path missing")
    for name, value in (("S2", s2_sha256), ("S3", s3_sha256)):
        if not SHA256_RE.fullmatch(value or ""):
            errors.append(f"{name} PDF SHA-256 missing or malformed")
    return {"admitted": not errors, "errors": errors,
            "metadata_shape_only": True, "native_build_authorized_by_this_function": False}
