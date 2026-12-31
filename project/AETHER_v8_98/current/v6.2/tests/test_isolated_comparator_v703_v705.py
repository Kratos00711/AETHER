import hashlib
import time
import pytest
from dataclasses import replace
from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.bmps_resource_accounting_v664 import ResourceRecord
from aether_v6.isolated_lifecycle_v700 import run_isolated_comparator

H1=hashlib.sha256(b'v703-seeds').hexdigest()
H2=hashlib.sha256(b'v703-worlds').hexdigest()
CTX=ExecutionContext('v703-toy','equal_wallclock','v703-block',H1,H2,'hw','sw',7)


def _direct_adapter():
    # Mimics a normal adapter return while preserving native units and phases.
    time.sleep(0.04)
    record=ResourceRecord(
        method_id='toy_method', condition_id=CTX.condition_id,
        budget_mode=CTX.budget_mode, test_seed_block=CTX.test_seed_block,
        test_seed_manifest_sha256=CTX.test_seed_manifest_sha256,
        evaluation_world_manifest_sha256=CTX.evaluation_world_manifest_sha256,
        hardware_fingerprint=CTX.hardware_fingerprint,
        software_fingerprint=CTX.software_fingerprint, algorithm_seed=CTX.algorithm_seed,
        inference_actions=3, native_work_unit='toy_decisions', native_work_count=3,
        inference_seconds=0.01, end_to_end_wall_seconds=0.02,
    ).validate()
    return {'action':'STOP','count':3}, record


def test_isolated_adapter_preserves_output_native_units_and_phase_counters():
    direct, direct_record = _direct_adapter()
    isolated, isolated_record = run_isolated_comparator(_direct_adapter, context=CTX, timeout_seconds=3)
    assert isolated == direct
    assert isolated_record.inference_actions == direct_record.inference_actions
    assert isolated_record.native_work_unit == direct_record.native_work_unit
    assert isolated_record.native_work_count == direct_record.native_work_count
    assert isolated_record.inference_seconds == direct_record.inference_seconds
    assert isolated_record.end_to_end_wall_seconds >= isolated_record.inference_seconds
    assert 'isolated whole-adapter process' in isolated_record.notes
    assert 'spawn-isolated adapter' in isolated_record.notes or 'isolated whole-adapter process' in isolated_record.notes


def test_isolated_adapter_fails_closed_on_worker_exception():
    def fail(): raise ValueError('intentional worker failure')
    with pytest.raises(RuntimeError, match='intentional worker failure'):
        run_isolated_comparator(fail, context=CTX, timeout_seconds=3)


def test_isolated_adapter_timeout_returns_no_record():
    def slow():
        time.sleep(2)
        return _direct_adapter()
    with pytest.raises(TimeoutError, match='no completed record'):
        run_isolated_comparator(slow, context=CTX, timeout_seconds=0.05)



@pytest.mark.parametrize("field", [
    "condition_id", "budget_mode", "test_seed_block",
    "test_seed_manifest_sha256", "evaluation_world_manifest_sha256",
    "hardware_fingerprint", "software_fingerprint", "algorithm_seed",
    "wallclock_measurement_method",
])
def test_isolated_adapter_rejects_execution_context_identity_mismatch(field):
    from dataclasses import replace

    changed = {
        "condition_id": "other-condition",
        "budget_mode": "equal_simulation",
        "test_seed_block": "other-block",
        "test_seed_manifest_sha256": "c" * 64,
        "evaluation_world_manifest_sha256": "d" * 64,
        "hardware_fingerprint": "other-hardware",
        "software_fingerprint": "other-software",
        "algorithm_seed": CTX.algorithm_seed + 1,
        "wallclock_measurement_method": "time.perf_counter",
    }[field]

    def mismatched():
        output, record = _direct_adapter()
        return output, replace(record, **{field: changed}).validate()

    with pytest.raises(ValueError, match="differs from execution context"):
        run_isolated_comparator(mismatched, context=CTX, timeout_seconds=3)
