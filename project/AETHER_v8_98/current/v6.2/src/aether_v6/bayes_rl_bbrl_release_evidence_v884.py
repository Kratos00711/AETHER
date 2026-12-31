"""Commit/release and paper-protocol evidence with strict provenance boundaries (v8.84)."""
from __future__ import annotations

SCHEMA = "aether.bbrl.release_and_article_evidence.v884"
RELEASE_TAG = "2.0"
RELEASE_COMMIT_ABBREVIATION = "5bc9913"

def build_record() -> dict:
    return {
        "schema": SCHEMA,
        "release_tag": RELEASE_TAG,
        "release_commit_abbreviation": RELEASE_COMMIT_ABBREVIATION,
        "full_commit_sha_verified": False,
        "source_archive_retrieved": False,
        "sboss_parser_source_inspected": False,
        "native_parser_test_performed": False,
        "s2_s3_downloaded_or_inspected": False,
        "historical_protocol": {
            "sampled_mdps": "N from test distribution",
            "trajectories_per_sampled_mdp": 1,
            "offline_online_timing_distinguished": True,
            "agent_receives_explicit_computation_budget": False,
        },
        "aether_protocol_equivalence_claimed": False,
    }

def validate_record(record: dict) -> dict:
    if not isinstance(record, dict) or record.get("schema") != SCHEMA:
        raise ValueError("invalid BBRL v8.84 evidence schema")
    if record.get("release_tag") != RELEASE_TAG:
        raise ValueError("unexpected release tag")
    if record.get("release_commit_abbreviation") != RELEASE_COMMIT_ABBREVIATION:
        raise ValueError("unexpected abbreviated release commit")
    forbidden_true = ("full_commit_sha_verified", "source_archive_retrieved",
                      "sboss_parser_source_inspected", "native_parser_test_performed",
                      "s2_s3_downloaded_or_inspected")
    for key in forbidden_true:
        if record.get(key) is not False:
            raise ValueError(f"unsupported evidence claim: {key}")
    if record.get("aether_protocol_equivalence_claimed") is not False:
        raise ValueError("historical BBRL protocol cannot certify AETHER protocol equivalence")
    hp = record.get("historical_protocol")
    if not isinstance(hp, dict) or hp.get("trajectories_per_sampled_mdp") != 1:
        raise ValueError("historical one-trajectory-per-MDP protocol boundary missing")
    return {"valid": True, "source_verified": False, "native_verified": False,
            "aether_protocol_equivalence": False}
