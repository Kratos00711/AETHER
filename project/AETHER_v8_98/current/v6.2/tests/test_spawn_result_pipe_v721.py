"""Regression tests for spawn-worker result-pipe draining (v7.21)."""
import hashlib
import multiprocessing
import pytest

from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.bmps_resource_accounting_v664 import ResourceRecord
from aether_v6.isolated_family_runner_v706 import run_spawn_isolated_adapter


def _large_result_worker(*, context, payload_bytes):
    """Return a payload larger than ordinary OS pipe buffers."""
    record = ResourceRecord(
        method_id="spawn_pipe_large_payload",
        condition_id=context.condition_id,
        budget_mode="equal_simulation",
        test_seed_block=context.test_seed_block,
        hardware_fingerprint=context.hardware_fingerprint,
        software_fingerprint=context.software_fingerprint,
        test_seed_manifest_sha256=context.test_seed_manifest_sha256,
        evaluation_world_manifest_sha256=context.evaluation_world_manifest_sha256,
        algorithm_seed=context.algorithm_seed,
        inference_actions=1,
        native_work_unit="payload_worker_calls",
        native_work_count=1,
    ).validate()
    return (b"a" * payload_bytes), record


def _context():
    h = lambda value: hashlib.sha256(value.encode()).hexdigest()
    return ExecutionContext(
        "spawn-pipe-v721", "equal_simulation", "spawn-pipe-test",
        h("seed-manifest"), h("world-manifest"), "test-hw", "test-sw", 71,
    ).validate()


@pytest.mark.skipif("spawn" not in multiprocessing.get_all_start_methods(),
                    reason="multiprocessing spawn unavailable")
def test_spawn_runner_drains_large_worker_result_without_pipe_deadlock():
    context = _context()
    output, record = run_spawn_isolated_adapter(
        __name__, "_large_result_worker", kwargs={
            "context": context, "payload_bytes": 8 * 1024 * 1024,
        }, context=context, timeout_seconds=20.0, sample_interval_seconds=0.01,
    )
    assert len(output) == 8 * 1024 * 1024
    assert output[:8] == b"a" * 8
    assert record.native_work_unit == "payload_worker_calls"
    assert record.native_work_count == 1
    assert "spawn-isolated adapter" in record.notes
