"""Public BBRL release-page provenance evidence (v8.87).

This module records observations from the public GitHub repository landing page.
It deliberately distinguishes repository metadata/changelog evidence from an
immutable source checkout. No commit SHA or native source claim is inferred.
"""
from __future__ import annotations
from copy import deepcopy
from typing import Any

SCHEMA = "aether.bbrl.public_release_evidence.v887"
REPOSITORY_URL = "https://github.com/mcastron/BBRL"
RELEASE_URL = "https://github.com/mcastron/BBRL/releases/tag/2.0"

OBSERVATIONS: dict[str, Any] = {
    "repository": {
        "owner_repo": "mcastron/BBRL",
        "default_branch_label_observed": "master",
        "commit_count_label_observed": 104,
        "top_level_entries_observed": ["data/distributions", "doc", "scripts", "src", "templates", ".travis.yml", "CMakeLists.txt", "LICENSE.md", "README.md"],
        "license_label_observed": "GPL-2.0",
        "project_language_description": "C++ open-source Bayesian reinforcement-learning benchmark library",
    },
    "release": {
        "version": "2.0",
        "release_date_label": "2016-02-18",
        "release_tag_url": RELEASE_URL,
        "release_is_pinned_to_full_commit_sha": False,
        "full_commit_sha": None,
        "archive_bytes_retrieved": False,
    },
    "changelog": {
        "v1_3_added": ["BFS3Agent", "SBOSSAgent", "BEBAgent"],
        "v1_4_sboss_parser_bug_fix": "SBOSSAgent parsing had parsed --delta by using the --C flag instead.",
        "v2_0_added_or_changed": [
            "modified version of fann library from version 2.2.0 in utils",
            "EAgent and ANNAgent",
            "ANNAgentFactory",
            "BBRL-export accepts agent and experiment files in two separate files",
            "--sl_samples_generation option for BBRL-DDS",
            "--new_agent_factory option for BBRL-DDS",
        ],
        "v2_0_delta_parser_correctness_verified": False,
    },
    "supplement_access": {
        "s1_pdf_bytes_retrieved": False,
        "s2_pdf_bytes_retrieved": False,
        "s3_pdf_bytes_retrieved": False,
        "direct_doi_open_attempted": True,
        "publisher_file_endpoint_open_attempted": True,
        "runtime_dns_resolution": "failed for doi.org, journals.plos.org, api.github.com and github.com during this batch",
    },
}

NON_CLAIMS = [
    "The landing page does not identify the exact full commit SHA associated with the 2.0 release.",
    "The release changelog does not prove that the v1.4 SBOSS --delta parser bug is fixed in the 2.0 source.",
    "A GPL-2.0 repository label is not a substitute for inspecting and hashing the exact LICENSE.md bytes in the pinned archive.",
    "The displayed source tree and CMakeLists.txt name do not establish the actual dependency graph or native buildability.",
    "The three PLOS supplementary PDF files were not retrieved; no formula or detailed FDM vector is claimed from them.",
]


def build_record() -> dict[str, Any]:
    return {"schema": SCHEMA, "repository_url": REPOSITORY_URL,
            "observations": deepcopy(OBSERVATIONS), "non_claims": list(NON_CLAIMS)}


def validate_record(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict) or record.get("schema") != SCHEMA:
        raise ValueError("invalid v8.87 schema")
    if record.get("repository_url") != REPOSITORY_URL:
        raise ValueError("repository identity mismatch")
    if record.get("observations") != OBSERVATIONS:
        raise ValueError("public release observations altered")
    if record.get("non_claims") != NON_CLAIMS:
        raise ValueError("evidence limitations altered")
    release = record["observations"]["release"]
    if release["full_commit_sha"] is not None or release["release_is_pinned_to_full_commit_sha"]:
        raise ValueError("cannot claim a source pin without a full immutable SHA")
    if release["archive_bytes_retrieved"]:
        raise ValueError("archive retrieval is not evidenced")
    ch = record["observations"]["changelog"]
    if ch["v2_0_delta_parser_correctness_verified"]:
        raise ValueError("release notes do not establish parser correctness")
    supp = record["observations"]["supplement_access"]
    if any(supp[k] for k in ("s1_pdf_bytes_retrieved", "s2_pdf_bytes_retrieved", "s3_pdf_bytes_retrieved")):
        raise ValueError("supplement bytes were not retrieved")
    return {"valid": True, "release": "2.0", "release_date": "2016-02-18",
            "full_commit_sha_pinned": False, "archive_retrieved": False,
            "historical_sboss_parser_bug_recorded": True,
            "v2_0_parser_fix_verified": False, "supplement_pdfs_retrieved": 0}
