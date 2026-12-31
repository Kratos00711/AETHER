"""Auditable human-review record for heterogeneous comparator cost models (v7.20).

The record is a workflow/integrity control, not a proof that a cost model is
correct. Approval is explicit and the evidence artifact remains independently
inspectable by reviewers.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Mapping

_SCHEMA = "aether.cost-model-review.v1"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _canonical_bytes(value: Mapping[str, object]) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def build_cost_model_review(
    *, cost_model_id: str, evidence_sha256: str, reviewer_id: str,
    decision: str, assumptions: list[str], units: Mapping[str, str],
    sensitivity: Mapping[str, object], applicability: list[str],
    reviewed_at: str,
) -> dict[str, object]:
    """Build a signed-by-integrity (not cryptographic identity) review record."""
    for name, value in (("cost_model_id", cost_model_id),
                        ("reviewer_id", reviewer_id), ("reviewed_at", reviewed_at)):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} must be a non-empty string")
    if not _SHA256.fullmatch(evidence_sha256):
        raise ValueError("evidence_sha256 must be lowercase SHA-256")
    if decision not in {"approved", "rejected", "needs_revision"}:
        raise ValueError("decision must be approved, rejected, or needs_revision")
    if not isinstance(assumptions, list) or not assumptions or any(
        not isinstance(x, str) or not x.strip() for x in assumptions
    ):
        raise ValueError("assumptions must be a non-empty list of descriptions")
    if not isinstance(units, Mapping) or len(units) < 2 or any(
        not isinstance(k, str) or not k.strip() or not isinstance(v, str) or not v.strip()
        for k, v in units.items()
    ):
        raise ValueError("units must map at least two non-empty native-unit names to definitions")
    if not isinstance(sensitivity, Mapping) or len(sensitivity) < 1:
        raise ValueError("sensitivity must contain at least one scenario/result")
    if not isinstance(applicability, list) or not applicability or any(
        not isinstance(x, str) or not x.strip() for x in applicability
    ):
        raise ValueError("applicability must be a non-empty list")
    payload: dict[str, object] = {
        "schema": _SCHEMA, "cost_model_id": cost_model_id,
        "evidence_sha256": evidence_sha256, "reviewer_id": reviewer_id,
        "decision": decision, "assumptions": list(assumptions),
        "units": dict(sorted(units.items())), "sensitivity": dict(sensitivity),
        "applicability": list(applicability), "reviewed_at": reviewed_at,
        "limitations": [
            "Reviewer identity is an asserted identifier, not cryptographically authenticated.",
            "Approval records review disposition; it does not guarantee model correctness.",
            "Applicability is limited to the explicitly listed methods, budgets and environments.",
        ],
    }
    payload["review_sha256"] = hashlib.sha256(_canonical_bytes(payload)).hexdigest()
    return payload


def verify_cost_model_review(review: Mapping[str, object], *, require_approval: bool = True) -> str:
    """Verify record integrity and return its evidence artifact digest."""
    if not isinstance(review, Mapping) or review.get("schema") != _SCHEMA:
        raise ValueError("unsupported cost-model review schema")
    supplied = review.get("review_sha256")
    if not isinstance(supplied, str) or not _SHA256.fullmatch(supplied):
        raise ValueError("review_sha256 must be lowercase SHA-256")
    payload = dict(review)
    del payload["review_sha256"]
    actual = hashlib.sha256(_canonical_bytes(payload)).hexdigest()
    if actual != supplied:
        raise ValueError("cost-model review checksum mismatch")
    evidence = review.get("evidence_sha256")
    if not isinstance(evidence, str) or not _SHA256.fullmatch(evidence):
        raise ValueError("invalid evidence_sha256")
    if require_approval and review.get("decision") != "approved":
        raise ValueError("cost model has not received explicit approval")
    return evidence


def cost_model_evidence_map(reviews: list[Mapping[str, object]]) -> dict[str, str]:
    """Return contract-builder evidence mapping from explicitly approved reviews."""
    if not isinstance(reviews, list):
        raise TypeError("reviews must be a list")
    result: dict[str, str] = {}
    for review in reviews:
        evidence = verify_cost_model_review(review, require_approval=True)
        model_id = review.get("cost_model_id")
        if not isinstance(model_id, str) or not model_id.strip():
            raise ValueError("review cost_model_id must be a non-empty string")
        if model_id in result:
            raise ValueError(f"duplicate cost-model review for {model_id!r}")
        result[model_id] = evidence
    return result
