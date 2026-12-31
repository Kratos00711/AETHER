"""Preregistration-ready comparator contract preflight (v7.19).

The contract records parity requirements and pairwise eligibility before
confirmatory execution. A matching cost-model ID and evidence digest are
necessary for heterogeneous native units, but do not establish that the
model is scientifically valid; that requires independent review.
"""
from __future__ import annotations

from dataclasses import asdict
import hashlib
import json
import re
from typing import Iterable, Mapping

from .comparator_eligibility_v714 import (
    ComparatorEligibilitySpec, assess_pairwise_eligibility,
)

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_SCHEMA = "aether.evaluation-contract.v1"


def _canonical_bytes(payload: Mapping[str, object]) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def build_preregistration_contract(
    *, contract_id: str,
    methods: Iterable[ComparatorEligibilitySpec],
    cost_model_evidence: Mapping[str, str] | None = None,
) -> dict[str, object]:
    """Build a deterministic draft contract or fail closed on parity gaps.

    `cost_model_evidence` maps a shared cost-model ID to the SHA-256 digest of
    the independently reviewed justification artifact. The digest is only an
    integrity pointer; review/validity is not inferred by this function.
    """
    if not isinstance(contract_id, str) or not contract_id.strip():
        raise ValueError("contract_id must be a non-empty string")
    specs = tuple(spec.validate() for spec in methods)
    if len(specs) < 2:
        raise ValueError("at least two comparator methods are required")
    ids = [spec.method_id for spec in specs]
    if len(set(ids)) != len(ids):
        raise ValueError("method_id values must be unique")

    evidence = {} if cost_model_evidence is None else dict(cost_model_evidence)
    for model_id, digest in evidence.items():
        if not isinstance(model_id, str) or not model_id.strip():
            raise ValueError("cost model evidence keys must be non-empty IDs")
        if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
            raise ValueError(f"cost model {model_id!r} evidence must be lowercase SHA-256")

    pairwise = []
    used_models = set()
    for i, left in enumerate(specs):
        for right in specs[i + 1:]:
            result = assess_pairwise_eligibility(left, right)
            reasons = list(result.reason_codes)
            eligibility_basis = "same_native_work_unit"
            if reasons:
                raise ValueError(
                    f"{left.method_id}/{right.method_id}: ineligible pair: {','.join(reasons)}"
                )
            if left.native_work_unit != right.native_work_unit:
                model_id = left.cost_model_id
                if not model_id or model_id != right.cost_model_id:
                    raise ValueError(
                        f"{left.method_id}/{right.method_id}: heterogeneous native units "
                        "need one shared cost-model ID"
                    )
                if model_id not in evidence:
                    raise ValueError(
                        f"cost model {model_id!r} needs an evidence SHA-256 in the contract"
                    )
                used_models.add(model_id)
                eligibility_basis = "shared_cost_model_evidence_digest"
            pairwise.append({
                "left_method_id": left.method_id,
                "right_method_id": right.method_id,
                "eligible": True,
                "eligibility_basis": eligibility_basis,
            })

    payload: dict[str, object] = {
        "schema": _SCHEMA,
        "contract_id": contract_id,
        "status": "draft_not_frozen",
        "methods": [asdict(spec) for spec in specs],
        "pairwise_eligibility": pairwise,
        "cost_model_evidence_sha256": {
            model_id: evidence[model_id] for model_id in sorted(used_models)
        },
        "limitations": [
            "Eligibility is a parity preflight, not evidence of method correctness.",
            "A cost-model digest establishes artifact identity, not scientific validity.",
            "This draft is not a preregistration freeze and authorizes no confirmatory run.",
        ],
    }
    payload["contract_sha256"] = hashlib.sha256(_canonical_bytes(payload)).hexdigest()
    return payload


def verify_preregistration_contract(contract: Mapping[str, object]) -> bool:
    """Verify schema and canonical payload digest; reject edited contracts."""
    if not isinstance(contract, Mapping) or contract.get("schema") != _SCHEMA:
        raise ValueError("unsupported evaluation contract schema")
    supplied = contract.get("contract_sha256")
    if not isinstance(supplied, str) or not _SHA256.fullmatch(supplied):
        raise ValueError("contract_sha256 must be lowercase SHA-256")
    payload = dict(contract)
    del payload["contract_sha256"]
    actual = hashlib.sha256(_canonical_bytes(payload)).hexdigest()
    if actual != supplied:
        raise ValueError("evaluation contract checksum mismatch")
    if contract.get("status") != "draft_not_frozen":
        raise ValueError("contract must remain explicitly unfrozen at this stage")
    return True
