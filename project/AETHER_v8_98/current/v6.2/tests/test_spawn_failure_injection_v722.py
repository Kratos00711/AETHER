"""Failure-injection coverage for spawn worker lifecycle (v7.22)."""
import hashlib
import multiprocessing
import os
import time

import pytest

from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.bmps_resource_accounting_v664 import ResourceRecord
from aether_v6.isolated_family_runner_v706 import (
    _decode_worker_result_envelope, _make_worker_result_envelope,
    run_spawn_isolated_adapter,
)


def _ctx():
    h = lambda s: hashlib.sha256(s.encode()).hexdigest()
    return ExecutionContext("failure-v722", "equal_simulation", "test",
        h("seed"), h("world"), "hw", "sw", 722).validate()


def _record(context):
    return ResourceRecord(method_id="failure_injection", condition_id="failure-v722",
        budget_mode="equal_simulation", test_seed_block=context.test_seed_block,
        hardware_fingerprint=context.hardware_fingerprint,
        software_fingerprint=context.software_fingerprint,
        test_seed_manifest_sha256=context.test_seed_manifest_sha256,
        evaluation_world_manifest_sha256=context.evaluation_world_manifest_sha256,
        algorithm_seed=context.algorithm_seed, inference_actions=1,
        native_work_unit="worker_calls", native_work_count=1).validate()


def _crash_worker(*, context):
    os._exit(23)


def _sleep_worker(*, context, seconds):
    time.sleep(seconds)
    return "late", _record(context)


def _ok_worker(*, context):
    return "ok", _record(context)


@pytest.mark.skipif("spawn" not in multiprocessing.get_all_start_methods(), reason="spawn unavailable")
def test_spawn_worker_crash_returns_clear_error_without_orphan():
    with pytest.raises(RuntimeError, match="without a result"):
        run_spawn_isolated_adapter(__name__, "_crash_worker", kwargs={"context": _ctx()},
                                   context=_ctx(), timeout_seconds=8)


@pytest.mark.skipif("spawn" not in multiprocessing.get_all_start_methods(), reason="spawn unavailable")
def test_spawn_timeout_terminates_worker_and_returns_no_record():
    with pytest.raises(TimeoutError, match="timed out"):
        run_spawn_isolated_adapter(__name__, "_sleep_worker",
            kwargs={"context": _ctx(), "seconds": 5}, context=_ctx(), timeout_seconds=0.4)


def test_malformed_result_envelope_is_rejected_before_deserialization():
    env = _make_worker_result_envelope("ok", _record(_ctx()))
    env["output_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="checksum mismatch"):
        _decode_worker_result_envelope(env)


@pytest.mark.skipif("spawn" not in multiprocessing.get_all_start_methods(), reason="spawn unavailable")
def test_parent_interruption_reaps_worker(monkeypatch):
    from aether_v6 import resource_sampling_v670
    original = resource_sampling_v670.ProcessTreeSampler.sample
    calls = {"n": 0}
    def interrupt_after_start(self, pid):
        calls["n"] += 1
        if calls["n"] >= 2:
            raise KeyboardInterrupt("injected parent interruption")
        return original(self, pid)
    monkeypatch.setattr(resource_sampling_v670.ProcessTreeSampler, "sample", interrupt_after_start)
    with pytest.raises(KeyboardInterrupt, match="injected"):
        run_spawn_isolated_adapter(__name__, "_sleep_worker",
            kwargs={"context": _ctx(), "seconds": 10}, context=_ctx(), timeout_seconds=20)
