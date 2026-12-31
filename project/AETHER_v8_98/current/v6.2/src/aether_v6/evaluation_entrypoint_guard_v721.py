"""Optional fail-closed development preflight for direct family entrypoints.

This is a guardrail for callers that explicitly provide a draft contract. It
is not a preregistration freeze and does not allocate seeds or authorize
confirmatory execution. Calls that omit all guard arguments preserve legacy
behavior for historical reproduction paths.
"""
from __future__ import annotations
from collections.abc import Mapping

from .evaluation_preflight_v720 import preflight_development_execution


def preflight_entrypoint(*, evaluation_contract=None, evaluation_method_id=None,
                         execution_stage="development"):
    supplied = evaluation_contract is not None
    if not supplied:
        if evaluation_method_id is not None or execution_stage != "development":
            raise ValueError(
                "evaluation_method_id/execution_stage require an evaluation_contract"
            )
        return None
    if not isinstance(evaluation_contract, Mapping):
        raise TypeError("evaluation_contract must be a mapping")
    return preflight_development_execution(
        evaluation_contract,
        method_id=evaluation_method_id or "",
        execution_stage=execution_stage,
    )
