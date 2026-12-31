import hashlib
import time
from dataclasses import replace

from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.bmps_resource_accounting_v664 import ResourceCaps, ResourceRecord
from aether_v6.resource_parity_panel_v945 import run_resource_parity_panel_v945


H_SEEDS = hashlib.sha256(b"synthetic-resource-panel-seeds").hexdigest()
H_WORLDS = hashlib.sha256(b"synthetic-resource-panel-worlds").hexdigest()
BASE = ExecutionContext(
    "synthetic-condition", "equal_wallclock", "synthetic-test-block",
    H_SEEDS, H_WORLDS, "synthetic-hw", "synthetic-sw", 11,
)


def _adapter(method_id, context, *, fail=False, delay=0.01):
    def run():
        if delay:
            time.sleep(delay)
        if fail:
            raise ValueError("synthetic adapter failure")
        record = ResourceRecord(
            method_id=method_id,
            condition_id=context.condition_id,
            budget_mode=context.budget_mode,
            test_seed_block=context.test_seed_block,
            test_seed_manifest_sha256=context.test_seed_manifest_sha256,
            evaluation_world_manifest_sha256=context.evaluation_world_manifest_sha256,
            hardware_fingerprint=context.hardware_fingerprint,
            software_fingerprint=context.software_fingerprint,
            algorithm_seed=context.algorithm_seed,
            test_episodes=2,
        ).validate()
        return {"synthetic": True}, record
    return run


def _panel(method_calls, contexts, *, timeout_seconds=3):
    return run_resource_parity_panel_v945(
        method_calls,
        contexts=contexts,
        expected_method_ids=["toy_a", "toy_b"],
        required_fields=["test_episodes"],
        caps=ResourceCaps(end_to_end_wall_seconds=10.0),
        timeout_seconds=timeout_seconds,
    )


def test_synthetic_panel_isolates_methods_and_allows_distinct_algorithm_seeds():
    contexts = {"toy_a": BASE, "toy_b": replace(BASE, algorithm_seed=12)}
    calls = {mid: _adapter(mid, contexts[mid]) for mid in contexts}

    result = _panel(calls, contexts)

    assert result["execution_stage"] == "development"
    assert result["eligible"] is True
    assert result["outcome_comparison_performed"] is False
    assert set(result["method_records"]) == {"toy_a", "toy_b"}
    assert all(row["status"] == "completed" for row in result["method_status"].values())


def test_synthetic_panel_retains_failure_and_continues_roster():
    contexts = {"toy_a": BASE, "toy_b": replace(BASE, algorithm_seed=12)}
    calls = {
        "toy_a": _adapter("toy_a", contexts["toy_a"], fail=True),
        "toy_b": _adapter("toy_b", contexts["toy_b"]),
    }

    result = _panel(calls, contexts)

    assert result["eligible"] is False
    assert result["method_status"]["toy_a"]["status"] == "failed"
    assert "synthetic adapter failure" in result["method_status"]["toy_a"]["error"]
    assert result["method_status"]["toy_b"]["status"] == "completed"
    assert "toy_b" in result["method_records"]


def test_synthetic_panel_timeout_is_retained_and_ineligible():
    contexts = {"toy_a": BASE, "toy_b": replace(BASE, algorithm_seed=12)}
    calls = {
        "toy_a": _adapter("toy_a", contexts["toy_a"], delay=3.0),
        "toy_b": _adapter("toy_b", contexts["toy_b"], delay=0),
    }

    result = _panel(calls, contexts, timeout_seconds=1.5)

    assert result["eligible"] is False
    assert result["method_status"]["toy_a"]["status"] == "timeout"
    assert result["method_status"]["toy_b"]["status"] == "completed"
