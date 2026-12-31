#!/usr/bin/env python3
"""S7: per-call decision latency of the corrected Track B v4 planner functions (pure Python harness).
Run on each machine you want to report: python timing_v914.py > timing_<machine>.json"""
import importlib.util, json, platform, random, statistics, subprocess, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
s = importlib.util.spec_from_file_location("rep", ROOT / "publication/v9_13_independent_scientific_audit/run_independent_replication.py")
M = importlib.util.module_from_spec(s); s.loader.exec_module(M)
rng = random.Random(20261206); N = 20000
pos_list = [tuple(rng.random() < 0.5 for _ in range(4)) for _ in range(N)]
def bench(fn, repeats=15):
    out = []
    for _ in range(repeats):
        t = time.perf_counter()
        for x in pos_list: fn(x)
        out.append((time.perf_counter() - t) / N * 1e6)
    return out
def ci(v):
    r = random.Random(1); m = sorted(statistics.mean(r.choices(v, k=len(v))) for _ in range(2000))
    return [m[50], m[1949]]
res = {"unit": "microseconds per call", "calls_per_repeat": N, "repeats": 15}
for name, fn in (("allocation_choices_all_three_baselines", lambda p: M.allocation_choices(p)),
                 ("adaptive_stopping_decision", lambda p: M.adaptive(p[0]))):
    v = bench(fn); res[name] = {"median": statistics.median(v), "mean": statistics.mean(v), "ci95_of_mean": ci(v), "min": min(v), "max": max(v)}
cpu = [l for l in subprocess.run(["lscpu"], capture_output=True, text=True).stdout.splitlines() if "Model name" in l or l.startswith("CPU(s):")]
res["hardware"] = {"cpu_lines": cpu, "platform": platform.platform(), "python": platform.python_version()}
res["scope_note"] = "Measures only these pure-Python planner functions on this machine. Not end-to-end latency and not a production claim."
print(json.dumps(res, indent=1))
