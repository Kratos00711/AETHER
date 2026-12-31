"""Small-instance exact-DP resource probe; never launches paper-scale sweeps."""
from __future__ import annotations
import json, platform, resource, time, tracemalloc
from pathlib import Path
from .bmps import exact_meta_dp


def run_probe(*, arms_values=(2, 3, 4, 5), horizons=(4, 6, 8), cost=0.01):
    rows = []
    for arms in arms_values:
        for horizon in horizons:
            tracemalloc.start()
            t0 = time.perf_counter()
            result = exact_meta_dp([1] * arms, [1] * arms, cost=cost, horizon=horizon)
            elapsed = time.perf_counter() - t0
            current, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            rows.append({
                "arms": arms, "horizon_total_actions": horizon,
                "max_computations": horizon - 1, "cost": cost,
                "visited_cached_states": int(result["states"]),
                "elapsed_seconds": elapsed,
                "python_tracemalloc_peak_bytes": int(peak),
                "value": float(result["value"]),
                "classification": "small_development_resource_probe_not_paper_scale",
            })
    return {
        "probe": "bmps_exact_dp_small_resource_probe_v663",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "cases": rows,
        "limitations": [
            "tracemalloc measures Python allocations, not total process RSS or native allocator memory",
            "results are machine- and interpreter-specific",
            "small horizons do not establish feasibility at horizon 25",
            "no paper-scale or confirmatory experiment was run",
        ],
    }


def write_probe(path: str | Path, **kwargs):
    result = run_probe(**kwargs)
    Path(path).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result
