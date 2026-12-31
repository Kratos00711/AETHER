"""Release-linked BBRL 2.0 commit identity evidence (v8.88).

The official GitHub release page exposes an abbreviated commit link. Following
that link resolves to this full commit-page URL. This records an observed
release-linked commit identity, not retrieval of the repository archive or
verification of the tag object through Git metadata/API.
"""
from __future__ import annotations

from copy import deepcopy
import re
from typing import Any

SCHEMA = "aether.bbrl.release_linked_commit_evidence.v888"
REPOSITORY_URL = "https://github.com/mcastron/BBRL"
RELEASE_URL = "https://github.com/mcastron/BBRL/releases/tag/2.0"
RELEASE_TAG = "2.0"
RELEASE_DATE = "2016-02-18"
SHORT_SHA = "5bc9913"
FULL_SHA = "5bc9913f022973dee8b5890fbae15edb900fdb0f"
COMMIT_URL = f"https://github.com/mcastron/BBRL/commit/{FULL_SHA}"

OBSERVATIONS: dict[str, Any] = {
    "repository": {
        "url": REPOSITORY_URL,
        "release_page_url": RELEASE_URL,
        "release_tag": RELEASE_TAG,
        "release_date_label": RELEASE_DATE,
        "release_page_shows_commit_link": SHORT_SHA,
        "commit_page_url_after_following_release_link": COMMIT_URL,
        "full_sha_in_commit_permalink": FULL_SHA,
        "release_linked_commit_prefix_matches": True,
        "tag_ref_object_or_api_target_verified": False,
        "commit_object_metadata_independently_verified": False,
    },
    "source_retrieval": {
        "commit_archive_retrieved": False,
        "archive_sha256": None,
        "extracted_source_tree_sha256_manifest": False,
        "license_bytes_retrieved": False,
        "cmake_graph_inspected": False,
        "sboss_parser_source_inspected": False,
        "native_build_performed": False,
        "native_parser_sentinel_performed": False,
    },
    "supplement_retrieval": {
        "article_index_lists_s1_s2_s3": True,
        "s1_pdf_bytes_retrieved": False,
        "s2_pdf_bytes_retrieved": False,
        "s3_pdf_bytes_retrieved": False,
        "s1_doi_open_succeeded": False,
        "s2_doi_open_succeeded": False,
        "s3_doi_open_succeeded": False,
        "pmc_alternative_open_succeeded": False,
        "runtime_dns_for_public_hosts_succeeded": False,
    },
    "admission": {
        "release_linked_commit_identity_observed": True,
        "immutable_source_snapshot_admitted": False,
        "historical_parser_bug_fix_verified_in_v2_0": False,
        "historical_s3_test_formula_verified": False,
        "aether_protocol_equivalence_claimed": False,
    },
}

NON_CLAIMS = [
    "The release-linked commit permalink resolves the abbreviated 5bc9913 link, but the Git tag object/ref target was not independently verified through Git metadata or the API.",
    "No commit archive bytes or extracted source files were retrieved; no archive or source-tree digest exists.",
    "The repository license label is not a substitute for the exact LICENSE.md bytes.",
    "The release notes and public landing page do not verify the v2.0 SBOSS --delta parser behavior.",
    "The S1/S2/S3 index links are visible in the article, but no original supplement PDF bytes were obtained or inspected.",
    "No S3 statistical formula, variance estimator, assumptions, or equivalence rule is inferred from the article's short description.",
]


def build_record() -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "observations": deepcopy(OBSERVATIONS),
        "non_claims": list(NON_CLAIMS),
    }


def validate_record(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict) or record.get("schema") != SCHEMA:
        raise ValueError("invalid v8.88 release-linked commit schema")
    if record.get("observations") != OBSERVATIONS:
        raise ValueError("release-linked commit observations altered or unsupported")
    if record.get("non_claims") != NON_CLAIMS:
        raise ValueError("evidence-boundary statements altered")

    repo = record["observations"]["repository"]
    sha = repo["full_sha_in_commit_permalink"]
    if not isinstance(sha, str) or re.fullmatch(r"[0-9a-f]{40}", sha) is None:
        raise ValueError("full commit permalink must contain exactly 40 lowercase hex characters")
    if sha[:7] != repo["release_page_shows_commit_link"]:
        raise ValueError("full SHA does not match the release page's abbreviated commit link")
    expected_url = f"https://github.com/mcastron/BBRL/commit/{sha}"
    if repo["commit_page_url_after_following_release_link"] != expected_url:
        raise ValueError("commit permalink does not match the observed full SHA")
    if repo["release_tag"] != RELEASE_TAG or repo["release_date_label"] != RELEASE_DATE:
        raise ValueError("release identity mismatch")
    if repo["tag_ref_object_or_api_target_verified"] is not False:
        raise ValueError("Git tag-object/API resolution is not evidenced")
    if repo["commit_object_metadata_independently_verified"] is not False:
        raise ValueError("independent commit-object metadata is not evidenced")

    source = record["observations"]["source_retrieval"]
    if any(source[k] for k in (
        "commit_archive_retrieved", "extracted_source_tree_sha256_manifest",
        "license_bytes_retrieved", "cmake_graph_inspected",
        "sboss_parser_source_inspected", "native_build_performed",
        "native_parser_sentinel_performed",
    )):
        raise ValueError("source retrieval/native inspection cannot be claimed without bytes")
    if source["archive_sha256"] is not None:
        raise ValueError("archive digest cannot exist before archive retrieval")

    supp = record["observations"]["supplement_retrieval"]
    if any(supp[k] for k in (
        "s1_pdf_bytes_retrieved", "s2_pdf_bytes_retrieved", "s3_pdf_bytes_retrieved",
        "s1_doi_open_succeeded", "s2_doi_open_succeeded", "s3_doi_open_succeeded",
        "pmc_alternative_open_succeeded", "runtime_dns_for_public_hosts_succeeded",
    )):
        raise ValueError("supplement retrieval/access success is not evidenced")

    admission = record["observations"]["admission"]
    if admission["immutable_source_snapshot_admitted"] is not False:
        raise ValueError("source admission must remain blocked")
    if admission["historical_parser_bug_fix_verified_in_v2_0"] is not False:
        raise ValueError("parser correctness cannot be inferred from release metadata")
    if admission["historical_s3_test_formula_verified"] is not False:
        raise ValueError("S3 formula cannot be inferred from article index metadata")
    if admission["aether_protocol_equivalence_claimed"] is not False:
        raise ValueError("historical BBRL protocol cannot certify AETHER equivalence")

    return {
        "valid": True,
        "release": RELEASE_TAG,
        "release_date": RELEASE_DATE,
        "release_linked_commit_sha_observed": sha,
        "tag_ref_target_independently_verified": False,
        "source_archive_retrieved": False,
        "source_admission": "BLOCKED",
        "supplement_pdfs_retrieved": 0,
        "native_parser_verified": False,
    }
