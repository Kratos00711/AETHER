"""Measurement perturbation diagnostics; estimates overhead, never subtracts it (v7.40)."""
from __future__ import annotations
import math, statistics, time
from typing import Callable


def _summary(values):
    x = sorted(float(v) for v in values)
    if not x or any(not math.isfinite(v) or v < 0 for v in x):
        raise ValueError("timing samples must be finite and nonnegative")
    return {"n": len(x), "median_seconds": statistics.median(x),
            "p95_seconds": x[min(len(x)-1, math.ceil(.95*len(x))-1)],
            "min_seconds": x[0], "max_seconds": x[-1]}


def benchmark_instrumentation_overhead(operation: Callable[[], object], *,
        warmups: int = 100, repetitions: int = 1000, batches: int = 7) -> dict:
    """Paired direct-vs-clock-wrapped no-op/callback diagnostic.

    The callback is invoked during warm-up and both measurement arms; it should
    be a cheap, side-effect-free representative operation. The returned estimate
    is descriptive for this interpreter/machine/load, not a correction factor,
    and must not be subtracted from reported runtime.
    """
    if not callable(operation): raise TypeError("operation must be callable")
    for name, value in (("warmups", warmups), ("repetitions", repetitions), ("batches", batches)):
        if isinstance(value, bool) or not isinstance(value, int) or value < (1 if name == "batches" else 0):
            raise ValueError(f"{name} has invalid value")
    if repetitions < 10 or batches < 3: raise ValueError("require repetitions >= 10 and batches >= 3")
    for _ in range(warmups): operation()
    direct, wrapped, timer_pair = [], [], []
    for batch_index in range(batches):
        def run_direct():
            d0=time.perf_counter_ns()
            for _ in range(repetitions): operation()
            d1=time.perf_counter_ns()
            return (d1-d0)/1e9/repetitions
        def run_wrapped():
            w0=time.perf_counter_ns()
            for _ in range(repetitions):
                t0=time.perf_counter_ns(); operation(); t1=time.perf_counter_ns()
                timer_pair.append((t1-t0)/1e9)
            w1=time.perf_counter_ns()
            return (w1-w0)/1e9/repetitions
        # Alternate measurement order to reduce systematic warm-up/order bias.
        if batch_index % 2 == 0:
            direct.append(run_direct()); wrapped.append(run_wrapped())
        else:
            wrapped.append(run_wrapped()); direct.append(run_direct())
    clock = time.get_clock_info("perf_counter")
    d, w = _summary(direct), _summary(wrapped)
    overhead = [max(0.0, b-a) for a,b in zip(direct, wrapped)]
    return {"schema": "aether.instrumentation-overhead.v1", "clock": "perf_counter_ns",
            "clock_resolution_seconds": clock.resolution, "clock_monotonic": clock.monotonic,
            "clock_adjustable": clock.adjustable, "warmups": warmups,
            "repetitions_per_batch": repetitions, "batches": batches,
            "direct_per_call": d, "wrapped_per_call": w,
            "paired_increment_per_call": _summary(overhead),
            "timer_pair_per_call": _summary(timer_pair),
            "interpretation": "diagnostic_only_no_runtime_subtraction_or_cross_machine_transfer"}


def calibrate_clock(*, samples: int = 10000) -> dict:
    if isinstance(samples, bool) or not isinstance(samples, int) or samples < 100:
        raise ValueError("samples must be an integer >= 100")
    deltas=[]; previous=time.perf_counter_ns()
    for _ in range(samples):
        current=time.perf_counter_ns(); deltas.append(current-previous); previous=current
    positive=[x for x in deltas if x > 0]
    info=time.get_clock_info("perf_counter")
    return {"schema":"aether.clock-calibration.v1", "clock":"perf_counter_ns",
            "declared_resolution_seconds":info.resolution, "monotonic":info.monotonic,
            "adjustable":info.adjustable, "samples":samples,
            "zero_delta_fraction":deltas.count(0)/samples,
            "minimum_positive_delta_ns":min(positive) if positive else None,
            "median_delta_ns":statistics.median(deltas),
            "p95_delta_ns":sorted(deltas)[math.ceil(.95*samples)-1],
            "warning":"observed deltas depend on scheduler, hardware and load; not a calibration guarantee"}
