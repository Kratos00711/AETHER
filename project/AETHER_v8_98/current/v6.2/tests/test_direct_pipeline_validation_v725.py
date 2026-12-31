import hashlib
import pytest
from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.bmps_resource_accounting_v664 import ResourceRecord
from aether_v6.direct_pipeline_validation_v725 import run_validated_direct_adapter


def context():
    h=lambda s: hashlib.sha256(s.encode()).hexdigest()
    return ExecutionContext("direct-v725", "equal_simulation", "test", h("seed"), h("world"), "hw", "sw", 725).validate()


def record(phases=True):
    c=context()
    values=dict(setup_seconds=0.01, inference_seconds=0.02, scoring_seconds=0.01) if phases else {}
    return ResourceRecord(method_id="direct", condition_id="direct-v725", budget_mode="equal_simulation",
        test_seed_block=c.test_seed_block, hardware_fingerprint=c.hardware_fingerprint,
        software_fingerprint=c.software_fingerprint, test_seed_manifest_sha256=c.test_seed_manifest_sha256,
        evaluation_world_manifest_sha256=c.evaluation_world_manifest_sha256,
        algorithm_seed=c.algorithm_seed, native_work_unit="calls", native_work_count=1, **values).validate()


def test_direct_adapter_validates_required_lifecycle_phases():
    out, rec = run_validated_direct_adapter("bamcp", lambda: ("ok", record()))
    assert out == "ok" and rec.method_id == "direct"


def test_direct_adapter_rejects_missing_lifecycle_phase():
    with pytest.raises(ValueError, match="required lifecycle phases"):
        run_validated_direct_adapter("bamcp", lambda: ("ok", record(False)))


def test_direct_adapter_rejects_wrong_return_shape():
    with pytest.raises(TypeError, match="ResourceRecord"):
        run_validated_direct_adapter("bamcp", lambda: "not-a-record")


def test_direct_adapter_binds_record_to_execution_context():
    c = context()
    out, rec = run_validated_direct_adapter(
        "bamcp", lambda: ("ok", record()), execution_context=c
    )
    assert out == "ok"
    assert rec.algorithm_seed == c.algorithm_seed


@pytest.mark.parametrize("field", [
    "condition_id", "budget_mode", "test_seed_block",
    "test_seed_manifest_sha256", "evaluation_world_manifest_sha256",
    "hardware_fingerprint", "software_fingerprint", "algorithm_seed",
    "wallclock_measurement_method",
])
def test_direct_adapter_rejects_record_from_different_execution_context(field):
    from dataclasses import replace
    c = context()
    changed = {
        "condition_id": "other-condition",
        "budget_mode": "equal_wallclock",
        "test_seed_block": "other-seeds",
        "test_seed_manifest_sha256": "c" * 64,
        "evaluation_world_manifest_sha256": "d" * 64,
        "hardware_fingerprint": "other-hardware",
        "software_fingerprint": "other-software",
        "algorithm_seed": c.algorithm_seed + 1,
        "wallclock_measurement_method": "time.perf_counter",
    }[field]
    bad_record = replace(record(), **{field: changed})
    with pytest.raises(ValueError, match="differs from execution context"):
        run_validated_direct_adapter(
            "bamcp", lambda: ("ok", bad_record), execution_context=c
        )


def test_direct_adapter_exception_propagates_without_success_record():
    def crash():
        raise RuntimeError("injected direct adapter failure")
    with pytest.raises(RuntimeError, match="injected direct adapter failure"):
        run_validated_direct_adapter("bamcp", crash, execution_context=context())
