"""Public upstream BBRL changelog evidence, with strict claim boundaries (v8.83).

This module records repository-page facts only. It does not turn mutable
master-branch metadata into a commit-pinned source inspection.
"""
from __future__ import annotations

SCHEMA = "aether.bbrl.public_upstream_evidence.v883"
REPOSITORY = "https://github.com/mcastron/BBRL"

def build_public_evidence_record(*, page_url: str = REPOSITORY) -> dict:
    if page_url != REPOSITORY:
        raise ValueError("unexpected repository evidence URL")
    return {
        "schema": SCHEMA,
        "repository": REPOSITORY,
        "evidence_scope": "public GitHub repository landing-page README/changelog metadata",
        "branch_observed": "master",
        "commit_pinned": False,
        "facts": {
            "repository_described_as_cpp_library": True,
            "landing_page_lists_cmake_file": True,
            "landing_page_lists_gpl_2_license": True,
            "changelog_v1_3_lists_bfs3_sboss_beb_agents": True,
            "changelog_v1_4_records_sboss_delta_parser_bugfix": True,
            "v1_4_bug_description": "SBOSSAgent parsing used --C when parsing --delta",
            "changelog_v2_0_lists_modified_fann_and_ann_agents": True
        },
        "interpretation": {
            "historical_sboss_parser_bug_documented": True,
            "current_release_parser_fix_verified_in_source": False,
            "exact_v2_0_commit_verified": False,
            "source_tree_downloaded": False,
            "cmake_graph_inspected": False,
            "license_bytes_verified": False,
            "native_build_performed": False,
            "native_parser_test_performed": False,
            "algorithm_parity_established": False
        },
        "required_followup": [
            "resolve the exact 2.0 release tag to a full immutable commit SHA",
            "inspect SBOSSAgent option registration and parsing in that source snapshot",
            "verify --delta and --C independently with a compiled upstream binary",
            "inspect CMake graph and exact GPL-2.0 license bytes from the same snapshot",
            "record native build and parser test logs with source-tree digest"
        ]
    }

def validate_public_evidence_record(record: dict) -> dict:
    if not isinstance(record, dict) or record.get("schema") != SCHEMA:
        raise ValueError("invalid public evidence schema")
    facts = record.get("facts")
    interpretation = record.get("interpretation")
    if not isinstance(facts, dict) or not isinstance(interpretation, dict):
        raise ValueError("facts and interpretation must be objects")
    if facts.get("changelog_v1_4_records_sboss_delta_parser_bugfix") is not True:
        raise ValueError("historical SBOSS parser bug evidence missing")
    if interpretation.get("current_release_parser_fix_verified_in_source") is not False:
        raise ValueError("mutable landing-page evidence cannot certify current source parser")
    if record.get("commit_pinned") is not False:
        raise ValueError("landing-page evidence must remain explicitly unpinned")
    return {"valid": True, "source_verified": False, "native_parser_verified": False}
