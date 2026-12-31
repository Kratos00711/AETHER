"""Sequential isolated lifecycle runner for development comparator commands.

Each declared phase executes in its own fresh process worker. The returned
aggregate preserves phase timings and measurement provenance; whole-pipeline
wall time is measured independently around orchestration. This is an execution
primitive, not an assertion that different algorithms have equivalent work.
"""
from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Mapping, Sequence

from .baseline_instrumentation_v668 import ExecutionContext
from .bmps_resource_accounting_v664 import ResourceRecord, aggregate_phase_records
from .isolated_resource_harness_v669 import measure_isolated_command

_ALLOWED = {"setup", "training", "tuning", "inference", "environment",
            "scoring", "validation", "test", "logging"}


def run_isolated_lifecycle(
    phases: Mapping[str, Sequence[str]], *, context: ExecutionContext,
    output_dir: str | os.PathLike, method_id: str,
    timeout_seconds: float | None = None,
    cwd: str | os.PathLike | None = None,
    env: Mapping[str, str] | None = None,
    test_episodes: int | None = None,
    evaluation_contract: Mapping[str, object] | None = None,
    evaluation_method_id: str | None = None,
    execution_stage: str = "development",
) -> tuple[dict[str, object], ResourceRecord]:
    """Execute ordered phase commands and return per-phase + aggregate records.

    Mapping insertion order defines the protocol order. Every phase must have a
    non-empty argv sequence. The aggregate deliberately does not infer episode
    counts, native work units, or causal equivalence from command names.
    """
    if evaluation_contract is not None:
        from .evaluation_preflight_v720 import preflight_development_execution
        preflight_development_execution(
            evaluation_contract, method_id=evaluation_method_id or "",
            execution_stage=execution_stage,
        )
    elif evaluation_method_id is not None or execution_stage != "development":
        raise ValueError("evaluation_method_id/execution_stage require an evaluation_contract")
    context.validate()
    if not isinstance(phases, Mapping) or not phases:
        raise ValueError("phases must be a non-empty ordered mapping")
    unknown = set(phases) - _ALLOWED
    if unknown:
        raise ValueError(f"unsupported lifecycle phases: {sorted(unknown)}")
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    records = []
    results: dict[str, object] = {}
    start = time.perf_counter()
    for index, (phase, command) in enumerate(phases.items()):
        if isinstance(command, (str, bytes)) or not isinstance(command, Sequence) or not command:
            raise ValueError(f"phase {phase} command must be a non-empty argv sequence")
        result, record = measure_isolated_command(
            command, context=context, output_dir=out / f"{index:02d}_{phase}",
            method_id=method_id, phase=phase, timeout_seconds=timeout_seconds,
            cwd=cwd, env=env, test_episodes=test_episodes,
        )
        results[phase] = result
        records.append(record)
        if not result.succeeded:
            # Preserve the failed phase record for diagnosis, but do not produce
            # an aggregate that could be mistaken for a completed lifecycle.
            raise RuntimeError(f"isolated lifecycle phase {phase!r} failed: {result.as_dict()}")
    wall = time.perf_counter() - start
    aggregate = aggregate_phase_records(records, pipeline_wall_seconds=wall)
    if evaluation_contract is not None:
        from .comparator_panel_audit_v727 import audit_contract_record
        audit_contract_record(evaluation_contract, aggregate)
    return {"phase_results": results, "phase_records": records,
            "pipeline_wall_seconds": wall}, aggregate


def _callable_worker(conn, call_blob):
    """Spawn worker: deserialize and execute one trusted development callable."""
    try:
        import cloudpickle
        call = cloudpickle.loads(call_blob)
        value = call()
        if (not isinstance(value, tuple) or len(value) != 2
                or not isinstance(value[1], ResourceRecord)):
            raise TypeError("isolated comparator callable must return (output, ResourceRecord)")
        from .isolated_family_runner_v706 import _make_worker_result_envelope
        conn.send((True, _make_worker_result_envelope(value[0], value[1])))
    except BaseException as exc:  # propagate worker failures without fabricating a record
        import traceback
        try:
            conn.send((False, type(exc).__name__, str(exc), traceback.format_exc()))
        except Exception:
            pass
    finally:
        conn.close()


def run_isolated_comparator(
    call, *, context: ExecutionContext, timeout_seconds: float | None = None,
    sample_interval_seconds: float = 0.02, gpu_device_index: int | None = None,
    evaluation_contract: Mapping[str, object] | None = None,
    evaluation_method_id: str | None = None,
    execution_stage: str = "development",
):
    """Run a complete in-process comparator adapter inside one fresh process.

    The callable must close over all required inputs and return ``(output,
    ResourceRecord)`` from the normal adapter. Its phase timings/native counts
    are preserved; outer process-tree CPU/RSS and end-to-end wall are attached
    with explicit measurement provenance. The callable is serialized with
    cloudpickle and executed under ``spawn`` so the worker does not inherit
    parent thread pools or CUDA runtime state. Captured objects must remain
    serializable; unsupported closures fail before worker launch. This wrapper
    isolates a *whole adapter call*, not each internal phase.
    """
    import multiprocessing as mp
    from dataclasses import replace
    import math
    from .resource_sampling_v670 import ProcessTreeSampler

    context.validate()
    from .evaluation_entrypoint_guard_v721 import preflight_entrypoint
    preflight_entrypoint(
        evaluation_contract=evaluation_contract,
        evaluation_method_id=evaluation_method_id,
        execution_stage=execution_stage,
    )
    if "spawn" not in mp.get_all_start_methods():
        raise RuntimeError("spawn multiprocessing is unavailable")
    if not callable(call):
        raise TypeError("call must be callable")
    try:
        import cloudpickle
    except ImportError as exc:
        raise RuntimeError("cloudpickle is required for spawn-isolated comparator callables") from exc
    call_blob = cloudpickle.dumps(call, protocol=5)
    if len(call_blob) > 64 * 1024 * 1024:
        raise ValueError("serialized comparator callable exceeds 64 MiB limit")
    if timeout_seconds is not None and (isinstance(timeout_seconds, bool)
            or not isinstance(timeout_seconds, (int, float)) or not math.isfinite(timeout_seconds)
            or timeout_seconds <= 0):
        raise ValueError("timeout_seconds must be positive or None")
    if isinstance(sample_interval_seconds, bool) or not isinstance(sample_interval_seconds, (int, float)) or not math.isfinite(sample_interval_seconds) or sample_interval_seconds <= 0:
        raise ValueError("sample_interval_seconds must be positive")

    ctx = mp.get_context("spawn")
    parent, child = ctx.Pipe(duplex=False)
    process = ctx.Process(target=_callable_worker, args=(child, call_blob), daemon=False)
    sampler = ProcessTreeSampler(gpu_device_index=gpu_device_index)
    started = time.perf_counter()
    payload = None
    received = False
    try:
        process.start()
        child.close()
        deadline = started + timeout_seconds if timeout_seconds is not None else None
        while process.is_alive() or not received:
            if not received and parent.poll(0.0):
                try:
                    payload = parent.recv()
                except EOFError as exc:
                    raise RuntimeError(
                        f"isolated comparator worker closed result pipe without a result "
                        f"(exitcode={process.exitcode})"
                    ) from exc
                received = True
            if process.is_alive():
                sampler.sample(process.pid)
            if deadline is not None and time.perf_counter() >= deadline:
                if process.is_alive():
                    process.terminate()
                    process.join(timeout=1.0)
                    if process.is_alive():
                        process.kill()
                        process.join()
                raise TimeoutError("isolated comparator exceeded timeout; no completed record returned")
            if not process.is_alive() and not received:
                if parent.poll(1.0):
                    try:
                        payload = parent.recv()
                    except EOFError as exc:
                        raise RuntimeError(
                            f"isolated comparator worker closed result pipe without a result "
                            f"(exitcode={process.exitcode})"
                        ) from exc
                    received = True
                else:
                    raise RuntimeError(
                        f"isolated comparator worker exited without a result (exitcode={process.exitcode})"
                    )
            if process.is_alive() or not received:
                time.sleep(float(sample_interval_seconds))
        process.join()
    finally:
        if process.is_alive():
            process.terminate()
            process.join(timeout=1.0)
            if process.is_alive():
                process.kill()
                process.join()
        parent.close()
        child.close()
        sampler.close()
        if process.exitcode is not None:
            try:
                process.close()
            except ValueError:
                pass
    wall = time.perf_counter() - started
    if not payload[0]:
        _, name, message, trace = payload
        raise RuntimeError(f"isolated comparator worker raised {name}: {message}\n{trace}")
    _, envelope = payload
    from .isolated_family_runner_v706 import _decode_worker_result_envelope
    output, record_data = _decode_worker_result_envelope(envelope)
    record = ResourceRecord(**record_data).validate()
    from .baseline_instrumentation_v668 import validate_record_execution_context
    validate_record_execution_context(
        record, context, label="isolated comparator ResourceRecord"
    )
    if evaluation_contract is not None:
        from .comparator_panel_audit_v727 import audit_contract_record
        audit_contract_record(evaluation_contract, record)
    cpu = sampler.peak_cpu_seconds
    rss = sampler.peak_rss_bytes
    gpu = sampler.peak_gpu_memory_bytes
    updated = replace(
        record,
        end_to_end_wall_seconds=wall,
        cpu_seconds=cpu,
        peak_rss_bytes=rss,
        peak_gpu_memory_bytes=gpu,
        cpu_measurement_method=sampler.cpu_method,
        rss_measurement_method=sampler.rss_method,
        gpu_measurement_method=sampler.gpu_method,
        notes=(record.notes + " | isolated whole-adapter process; phase timings preserved from adapter; "
               "outer wall includes worker startup; CPU/RSS/GPU are sampled process-tree measurements").strip(" |"),
    ).validate()
    return output, updated
