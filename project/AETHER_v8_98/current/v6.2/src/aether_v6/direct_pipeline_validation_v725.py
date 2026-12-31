"""Opt-in lifecycle and execution-context enforcement for direct adapter calls.

The wrapper validates the returned ResourceRecord but does not claim that every
external direct call uses this wrapper. The isolated dispatcher has its own
mandatory enforcement path.
"""
from __future__ import annotations

from typing import Callable, Any


def run_validated_direct_adapter(
    family: str,
    adapter: Callable[..., tuple[Any, Any]],
    *args,
    execution_context=None,
    evaluation_contract=None,
    evaluation_method_id: str | None = None,
    execution_stage: str = "development",
    **kwargs,
):
    """Run a direct adapter and validate its lifecycle and optional run identity.

    ``execution_context`` is deliberately keyword-only and is not forwarded to
    the adapter. When provided, all run-defining identity fields must match the
    returned record exactly. This checks provenance binding, not determinism.
    """
    if not callable(adapter):
        raise TypeError("adapter must be callable")
    if evaluation_contract is not None:
        from .evaluation_preflight_v720 import preflight_development_execution
        preflight_development_execution(evaluation_contract, method_id=evaluation_method_id or "",
                                        execution_stage=execution_stage)
    elif evaluation_method_id is not None or execution_stage != "development":
        raise ValueError("evaluation_method_id/execution_stage require evaluation_contract")
    result = adapter(*args, **kwargs)
    if not isinstance(result, tuple) or len(result) != 2:
        raise TypeError("direct adapter must return (output, ResourceRecord)")
    output, record = result
    from .bmps_resource_accounting_v664 import ResourceRecord
    if not isinstance(record, ResourceRecord):
        raise TypeError("direct adapter result must include a ResourceRecord")
    record.validate()
    if execution_context is not None:
        from .baseline_instrumentation_v668 import validate_record_execution_context
        validate_record_execution_context(
            record, execution_context, label="direct adapter ResourceRecord"
        )
    if evaluation_contract is not None:
        from .comparator_panel_audit_v727 import audit_contract_record
        audit_contract_record(evaluation_contract, record)
    elif evaluation_method_id is not None:
        raise ValueError("evaluation_method_id requires evaluation_contract")
    from .comparator_eligibility_v714 import validate_recorded_lifecycle_phases
    validate_recorded_lifecycle_phases(family, record)
    return output, record
