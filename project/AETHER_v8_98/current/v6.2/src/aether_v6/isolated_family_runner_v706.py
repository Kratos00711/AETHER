"""Spawn-safe import-path isolation for AETHER comparator family adapters.

The worker imports a module-level callable by qualified name and receives only
picklable args/kwargs. This avoids inheriting parent thread pools/CUDA state via
fork. It is an opt-in execution boundary; algorithms and native counters remain
owned by their existing adapters.
"""
from __future__ import annotations

import importlib
import math
import hashlib
import json
import pickle
import multiprocessing as mp
import os
import time
from dataclasses import replace
from typing import Any

from .baseline_instrumentation_v668 import ExecutionContext
from .bmps_resource_accounting_v664 import ResourceRecord

FAMILY_ADAPTERS = {
    "bandit": ("aether_v6.bandit_pipeline_v681_v682", "run_bandit_comparator_episode"),
    "voc": ("aether_v6.voc_pipeline_v683_v684", "run_voc_comparator_episode"),
    "bmps": ("aether_v6.bmps_pipeline_v691", "run_bmps_full_pipeline"),
    "bamcp": ("aether_v6.search_pipeline_v687_v688", "run_bamcp_search_pipeline"),
    "uct": ("aether_v6.search_pipeline_v687_v688", "run_uct_search_pipeline"),
    "exact_dp": ("aether_v6.advanced_baseline_pipeline_v692_v693", "run_exact_dp_decision_pipeline"),
    "dqn": ("aether_v6.dqn_spawn_worker_v709", "run_dqn_spawn_worker"),
}


def _resolve(module_name: str, qualname: str):
    if "<locals>" in qualname.split("."):
        raise ValueError("worker target must be importable at module scope")
    obj: Any = importlib.import_module(module_name)
    for part in qualname.split("."):
        obj = getattr(obj, part)
    if not callable(obj):
        raise TypeError("worker target is not callable")
    return obj


_WORKER_ENVELOPE_SCHEMA = "aether.spawn-result.v1"
# Explicit protocol bounds: prevent unbounded deserialization payloads. These
# are transport limits, not scientific method budgets.
MAX_WORKER_OUTPUT_BYTES = 256 * 1024 * 1024
MAX_WORKER_RECORD_BYTES = 4 * 1024 * 1024


def _canonical_record_bytes(record_data: dict[str, Any]) -> bytes:
    return json.dumps(record_data, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def _make_worker_result_envelope(output: Any, record: ResourceRecord) -> dict[str, Any]:
    """Create a versioned, checksummed worker result without changing adapter output."""
    output_blob = pickle.dumps(output, protocol=5)
    if len(output_blob) > MAX_WORKER_OUTPUT_BYTES:
        raise ValueError("worker output payload exceeds configured size limit")
    record_data = record.as_dict()
    record_blob = _canonical_record_bytes(record_data)
    if len(record_blob) > MAX_WORKER_RECORD_BYTES:
        raise ValueError("worker record payload exceeds configured size limit")
    return {
        "schema": _WORKER_ENVELOPE_SCHEMA,
        "output_blob": output_blob,
        "output_sha256": hashlib.sha256(output_blob).hexdigest(),
        "record": record_data,
        "record_sha256": hashlib.sha256(record_blob).hexdigest(),
    }


def _decode_worker_result_envelope(envelope: dict[str, Any]) -> tuple[Any, dict[str, Any]]:
    if not isinstance(envelope, dict) or envelope.get("schema") != _WORKER_ENVELOPE_SCHEMA:
        raise ValueError("unsupported or malformed worker result envelope")
    output_blob = envelope.get("output_blob")
    if not isinstance(output_blob, bytes):
        raise ValueError("worker output payload must be bytes")
    if len(output_blob) > MAX_WORKER_OUTPUT_BYTES:
        raise ValueError("worker output payload exceeds configured size limit")
    if hashlib.sha256(output_blob).hexdigest() != envelope.get("output_sha256"):
        raise ValueError("worker output checksum mismatch")
    record_data = envelope.get("record")
    if not isinstance(record_data, dict):
        raise ValueError("worker record payload must be a mapping")
    record_blob = _canonical_record_bytes(record_data)
    if len(record_blob) > MAX_WORKER_RECORD_BYTES:
        raise ValueError("worker record payload exceeds configured size limit")
    if hashlib.sha256(record_blob).hexdigest() != envelope.get("record_sha256"):
        raise ValueError("worker record checksum mismatch")
    try:
        output = pickle.loads(output_blob)
    except Exception as exc:
        raise ValueError("worker output payload cannot be decoded") from exc
    return output, record_data


def _spawn_worker(conn, module_name, qualname, args, kwargs):
    try:
        fn = _resolve(module_name, qualname)
        value = fn(*args, **kwargs)
        if not isinstance(value, tuple) or len(value) != 2:
            raise TypeError("comparator adapter must return (output, assembled_pipeline)")
        record = getattr(value[1], "record", value[1])
        if not isinstance(record, ResourceRecord):
            raise TypeError("adapter result must contain a ResourceRecord")
        conn.send((True, _make_worker_result_envelope(value[0], record)))
    except BaseException as exc:
        import traceback
        try:
            conn.send((False, type(exc).__name__, str(exc), traceback.format_exc()))
        except Exception:
            pass
    finally:
        conn.close()


def run_spawn_isolated_adapter(module_name: str, qualname: str, args=(), kwargs=None, *,
                               context: ExecutionContext, timeout_seconds: float = 300.0,
                               sample_interval_seconds: float = 0.02,
                               evaluation_contract: dict[str, Any] | None = None,
                               evaluation_method_id: str | None = None,
                               execution_stage: str = "development"):
    """Run an importable adapter using multiprocessing ``spawn``.

    All args/kwargs must be spawn-picklable. The returned output and native
    algorithm counters are unchanged; outer wall/CPU/RSS are explicitly marked
    as sampled process-tree measurements.
    """
    from .resource_sampling_v670 import ProcessTreeSampler
    context.validate()
    if evaluation_contract is not None:
        from .evaluation_preflight_v720 import preflight_development_execution
        preflight_development_execution(evaluation_contract, method_id=evaluation_method_id or "",
                                        execution_stage=execution_stage)
    elif evaluation_method_id is not None or execution_stage != "development":
        raise ValueError("evaluation_method_id/execution_stage require evaluation_contract")
    if os.name != "posix" and "spawn" not in mp.get_all_start_methods():
        raise RuntimeError("spawn multiprocessing is unavailable")
    for name, value in (("timeout_seconds", timeout_seconds),
                        ("sample_interval_seconds", sample_interval_seconds)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be finite and positive")
    if not isinstance(module_name, str) or not module_name or not isinstance(qualname, str) or not qualname:
        raise ValueError("module_name and qualname must be non-empty strings")
    if kwargs is None:
        kwargs = {}
    if not isinstance(args, (tuple, list)) or not isinstance(kwargs, dict):
        raise TypeError("args must be tuple/list and kwargs must be a dict")

    ctx = mp.get_context("spawn")
    parent, child = ctx.Pipe(duplex=False)
    process = ctx.Process(target=_spawn_worker,
                          args=(child, module_name, qualname, tuple(args), kwargs), daemon=False)
    sampler = ProcessTreeSampler()
    start = time.perf_counter()
    try:
        process.start()
    except BaseException:
        parent.close(); child.close(); sampler.close()
        raise
    child.close()
    deadline = start + float(timeout_seconds)
    payload = None
    received = False
    try:
        # Drain the pipe while the child is alive. Waiting for process exit
        # before recv() can deadlock when a valid result exceeds the OS pipe
        # buffer: the child blocks in Connection.send(), while the parent
        # waits for that child to exit. Keep sampling until the child exits,
        # but consume the single result as soon as it becomes readable.
        while process.is_alive() or not received:
            if not received and parent.poll(0.0):
                try:
                    payload = parent.recv()
                except EOFError as exc:
                    raise RuntimeError(
                        f"spawn worker closed result pipe without a result (exitcode={process.exitcode})"
                    ) from exc
                received = True
            if process.is_alive():
                sampler.sample(process.pid)
            if time.perf_counter() >= deadline:
                if process.is_alive():
                    process.terminate()
                    process.join(timeout=1.0)
                    if process.is_alive():
                        process.kill()
                        process.join()
                raise TimeoutError("spawn-isolated adapter timed out; no completed record returned")
            if not process.is_alive() and not received:
                # A final bounded poll handles data flushed just before exit.
                if parent.poll(2.0):
                    try:
                        payload = parent.recv()
                    except EOFError as exc:
                        raise RuntimeError(
                            f"spawn worker closed result pipe without a result (exitcode={process.exitcode})"
                        ) from exc
                    received = True
                else:
                    process.join()
                    raise RuntimeError(
                        f"spawn worker exited without result (exitcode={process.exitcode})"
                    )
            if process.is_alive() or not received:
                time.sleep(float(sample_interval_seconds))
        process.join()
    finally:
        # Every exit path (timeout, malformed transport, caller interruption,
        # or unexpected exception) must leave no orphan worker behind.
        if process.is_alive():
            process.terminate()
            process.join(timeout=1.0)
            if process.is_alive():
                process.kill()
                process.join()
        parent.close()
        sampler.close()
        if process.exitcode is not None:
            try:
                process.close()
            except ValueError:
                pass
    wall = time.perf_counter() - start
    if not payload[0]:
        _, name, message, trace = payload
        raise RuntimeError(f"spawn worker raised {name}: {message}\n{trace}")
    _, envelope = payload
    output, record_data = _decode_worker_result_envelope(envelope)
    record = ResourceRecord(**record_data).validate()
    from .baseline_instrumentation_v668 import validate_record_execution_context
    validate_record_execution_context(
        record, context, label="spawn-isolated ResourceRecord"
    )
    if evaluation_contract is not None:
        from .comparator_panel_audit_v727 import audit_contract_record
        audit_contract_record(evaluation_contract, record)
    record = replace(record, end_to_end_wall_seconds=wall,
        cpu_seconds=sampler.peak_cpu_seconds, peak_rss_bytes=sampler.peak_rss_bytes,
        peak_gpu_memory_bytes=sampler.peak_gpu_memory_bytes,
        cpu_measurement_method=sampler.cpu_method, rss_measurement_method=sampler.rss_method,
        gpu_measurement_method=sampler.gpu_method,
        notes=(record.notes + " | spawn-isolated adapter; worker startup included in outer wall; "
               "CPU/RSS/GPU are sampled process-tree measurements").strip(" |"))
    return output, record.validate()


def run_isolated_family_adapter(family: str, *args, context: ExecutionContext,
                                timeout_seconds: float = 300.0,
                                evaluation_contract: dict[str, Any] | None = None,
                                evaluation_method_id: str | None = None,
                                execution_stage: str = "development", **kwargs):
    """Dispatch a comparator; optionally require a draft-contract preflight.

    Supplying a contract activates a fail-closed development-only gate before
    process creation. The contract is never passed to or interpreted by the
    algorithm worker, and cannot authorize confirmatory execution.
    """
    if evaluation_contract is not None:
        from .evaluation_preflight_v720 import preflight_development_execution
        preflight_development_execution(
            evaluation_contract, method_id=evaluation_method_id or "",
            execution_stage=execution_stage,
        )
    elif evaluation_method_id is not None or execution_stage != "development":
        raise ValueError("evaluation_method_id/execution_stage require an evaluation_contract")
    if family not in FAMILY_ADAPTERS:
        raise ValueError(f"unsupported comparator family {family!r}; choose {sorted(FAMILY_ADAPTERS)}")
    module_name, qualname = FAMILY_ADAPTERS[family]
    # Most adapters accept context as a keyword. Validate that callers do not
    # accidentally provide a conflicting context in kwargs.
    if "context" in kwargs:
        raise ValueError("pass context through the dedicated context argument")
    kwargs["context"] = context
    output, record = run_spawn_isolated_adapter(
        module_name, qualname, args, kwargs,
        context=context, timeout_seconds=timeout_seconds,
        evaluation_contract=evaluation_contract,
        evaluation_method_id=evaluation_method_id,
        execution_stage=execution_stage,
    )
    # Enforce the declared lifecycle contract on every completed isolated
    # family call, not only on the repeatability test fixtures.
    from .comparator_eligibility_v714 import validate_recorded_lifecycle_phases
    validate_recorded_lifecycle_phases(family, record)
    if evaluation_contract is not None:
        from .comparator_panel_audit_v727 import audit_contract_record
        audit_contract_record(evaluation_contract, record)
    return output, record
