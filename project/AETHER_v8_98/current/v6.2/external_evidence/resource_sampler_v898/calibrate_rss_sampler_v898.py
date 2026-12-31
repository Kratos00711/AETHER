#!/usr/bin/env python3
"""Calibrate sampled process-tree RSS against a controlled child allocation."""
from __future__ import annotations
import json, os, subprocess, sys, time
from pathlib import Path
from aether_v6.resource_sampling_v670 import ProcessTreeSampler

ALLOC_MIB = 128
HOLD_SECONDS = 1.5
POLL_SECONDS = 0.025
child_code = (
    "import time; n=128*1024*1024; b=bytearray(n); "
    "[(b.__setitem__(i, 1)) for i in range(0, n, 4096)]; "
    "time.sleep(1.5)"
)
proc = subprocess.Popen([sys.executable, "-c", child_code])
sampler = ProcessTreeSampler()
start = time.monotonic()
try:
    while proc.poll() is None:
        sampler.sample(proc.pid)
        time.sleep(POLL_SECONDS)
    rc = proc.wait()
finally:
    sampler.close()
elapsed = time.monotonic() - start
result = {
    "allocation_mib": ALLOC_MIB,
    "hold_seconds": HOLD_SECONDS,
    "poll_interval_seconds": POLL_SECONDS,
    "return_code": rc,
    "elapsed_seconds": elapsed,
    "samples": sampler.samples,
    "peak_sampled_process_tree_rss_bytes": sampler.peak_rss_bytes,
    "peak_sampled_process_tree_rss_mib": (sampler.peak_rss_bytes / (1024**2)) if sampler.peak_rss_bytes is not None else None,
    "peak_sampled_process_tree_cpu_seconds": sampler.peak_cpu_seconds,
    "rss_method": sampler.rss_method,
    "cpu_method": sampler.cpu_method,
    "interpretation": "Controlled child allocation calibration; sampled peak, not OS high-water mark. Parent/child RSS is summed and may double-count shared pages.",
}
print(json.dumps(result, indent=2))
if rc != 0 or sampler.samples < 10 or sampler.peak_rss_bytes is None:
    raise SystemExit("calibration failed: insufficient samples or missing RSS")
