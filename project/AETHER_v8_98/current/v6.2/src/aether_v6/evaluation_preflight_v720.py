"""Fail-closed development-only evaluation contract preflight (v7.20)."""
from __future__ import annotations
from typing import Mapping

from .evaluation_contract_v719 import verify_preregistration_contract


def preflight_development_execution(
    contract: Mapping[str, object], *, method_id: str, execution_stage: str = "development",
) -> dict[str, object]:
    """Validate a draft contract before a development adapter is launched.

    Draft contracts cannot authorize confirmatory execution. This function
    performs no seed allocation, manifest mutation, or experiment execution.
    """
    if execution_stage != "development":
        raise ValueError("unfrozen evaluation contracts cannot authorize confirmatory execution")
    if not isinstance(method_id, str) or not method_id.strip():
        raise ValueError("method_id must be a non-empty string")
    verify_preregistration_contract(contract)
    methods = contract.get("methods")
    if not isinstance(methods, list):
        raise ValueError("contract methods must be a list")
    declared = {item.get("method_id") for item in methods if isinstance(item, Mapping)}
    if method_id not in declared:
        raise ValueError(f"method_id {method_id!r} is not declared in the evaluation contract")
    return {
        "status": "development_preflight_passed",
        "contract_id": contract.get("contract_id"),
        "contract_sha256": contract.get("contract_sha256"),
        "method_id": method_id,
        "execution_stage": "development",
        "confirmatory_authorized": False,
        "seed_allocation_performed": False,
    }
