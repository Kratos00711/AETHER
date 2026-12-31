"""Development-only per-method isolation and resource-parity preflight.

Each adapter runs in a fresh spawned process through ``run_isolated_comparator``.
This panel records failures/timeouts and never treats a partial method roster as
eligible. It audits resource completeness only; it does not compare outcomes or
establish scientific equivalence between unlike native work units.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import Any

from .baseline_instrumentation_v668 import ExecutionContext
from .bmps_resource_accounting_v664 import ResourceCaps, ResourceRecord, audit_matched_comparison
from .isolated_lifecycle_v700 import run_isolated_comparator


_SHARED_CONTEXT_FIELDS = (
    "condition_id", "budget_mode", "test_seed_block",
    "test_seed_manifest_sha256", "evaluation_world_manifest_sha256",
    "hardware_fingerprint", "software_fingerprint", "wallclock_measurement_method",
)


def run_resource_parity_panel_v945(
    method_calls: Mapping[str, Callable[[], tuple[Any, ResourceRecord]]],
    *,
    contexts: Mapping[str, ExecutionContext],
    expected_method_ids: Sequence[str],
    required_fields: Sequence[str],
    caps: ResourceCaps,
    timeout_seconds: float,
    sample_interval_seconds: float = 0.02,
    gpu_device_index: int | None = None,
    evaluation_contract: Mapping[str, object] | None = None,
) -> dict[str, Any]:
    """Run each method adapter separately and audit the complete resource panel.

    ``algorithm_seed`` may differ between methods; all declared evaluation,
    condition, hardware and software identities must match. Only the
    development execution stage is permitted. Failures are retained per method
    and prevent resource-panel eligibility without fabricating a record.
    """
    if not isinstance(method_calls, Mapping) or not method_calls:
        raise ValueError("method_calls must be a non-empty mapping")
    if not isinstance(contexts, Mapping):
        raise TypeError("contexts must be a mapping")
    if isinstance(expected_method_ids, (str, bytes)) or not isinstance(expected_method_ids, Sequence):
        raise TypeError("expected_method_ids must be a sequence")
    expected = list(expected_method_ids)
    if not expected or any(not isinstance(x, str) or not x.strip() for x in expected):
        raise ValueError("expected_method_ids must contain non-empty IDs")
    if len(expected) != len(set(expected)):
        raise ValueError("expected_method_ids must be unique")
    if set(method_calls) != set(expected) or set(contexts) != set(expected):
        raise ValueError("method calls, contexts, and expected roster must match exactly")
    if any(not callable(method_calls[mid]) for mid in expected):
        raise TypeError("every method adapter must be callable")
    for mid in expected:
        contexts[mid].validate()
    reference = contexts[expected[0]]
    for mid in expected[1:]:
        other = contexts[mid]
        for field in _SHARED_CONTEXT_FIELDS:
            if getattr(other, field) != getattr(reference, field):
                raise ValueError(f"method contexts do not share {field}")

    result: dict[str, Any] = {
        "schema": "aether.resource-parity-panel.v945",
        "classification": "development_resource_parity_panel_only",
        "execution_stage": "development",
        "execution_order": list(expected),
        "order_randomized": False,
        "order_effect_control": "not controlled; repeat with balanced/randomized order before claims",
        "method_status": {},
        "method_records": {},
        "method_outputs": {},
        "eligible": False,
        "comparison_audit": None,
        "outcome_comparison_performed": False,
    }
    records: list[ResourceRecord] = []
    for method_id in expected:
        try:
            output, record = run_isolated_comparator(
                method_calls[method_id], context=contexts[method_id],
                timeout_seconds=timeout_seconds,
                sample_interval_seconds=sample_interval_seconds,
                gpu_device_index=gpu_device_index,
                evaluation_contract=evaluation_contract,
                evaluation_method_id=method_id if evaluation_contract is not None else None,
                execution_stage="development",
            )
            if record.method_id != method_id:
                raise ValueError(
                    f"adapter returned record for {record.method_id!r}, expected {method_id!r}"
                )
            records.append(record)
            result["method_status"][method_id] = {"status": "completed"}
            result["method_records"][method_id] = record.as_dict()
            result["method_outputs"][method_id] = output
        except TimeoutError as exc:
            result["method_status"][method_id] = {
                "status": "timeout", "error_type": type(exc).__name__, "error": str(exc),
            }
        except Exception as exc:
            result["method_status"][method_id] = {
                "status": "failed", "error_type": type(exc).__name__, "error": str(exc),
            }

    if any(row["status"] != "completed" for row in result["method_status"].values()):
        result["block_reason"] = "one or more methods failed or timed out; partial panel is not eligible"
        return result
    try:
        audit = audit_matched_comparison(
            records, required_fields=required_fields, caps=caps,
            expected_method_ids=expected,
        )
    except Exception as exc:
        result["comparison_audit"] = {
            "eligible": False, "audit_error_type": type(exc).__name__, "audit_error": str(exc),
        }
        result["block_reason"] = "resource comparison audit rejected the panel"
        return result
    result["comparison_audit"] = audit
    result["eligible"] = bool(audit.get("eligible", False))
    if not result["eligible"]:
        result["block_reason"] = "resource measurements or shared caps are incomplete/violated"
    return result
