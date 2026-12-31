#!/usr/bin/env python3
"""Run pytest one file at a time with a hard per-file timeout (v7.22).

This is a diagnostic runner, not a replacement for the project's canonical test
command. Timeouts and nonzero exits are preserved as distinct statuses.
"""
from __future__ import annotations
import argparse, json, subprocess, sys, time, os, signal
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--test-dir", default="tests")
    ap.add_argument("--timeout-seconds", type=float, default=120.0)
    ap.add_argument("--report", default="test_diagnostics_v722.json")
    ap.add_argument("--pytest-arg", action="append", default=[])
    ns = ap.parse_args()
    root = Path.cwd()
    files = sorted(Path(ns.test_dir).glob("test_*.py"))
    if not files:
        ap.error(f"no test_*.py files found in {ns.test_dir}")
    rows = []
    for file in files:
        cmd = [sys.executable, "-m", "pytest", "-q", str(file), *ns.pytest_arg]
        started = time.monotonic()
        import tempfile
        with tempfile.TemporaryFile(mode="w+t", encoding="utf-8") as out_f, \
             tempfile.TemporaryFile(mode="w+t", encoding="utf-8") as err_f:
            proc = subprocess.Popen(cmd, cwd=root, stdout=out_f, stderr=err_f,
                                    text=True, start_new_session=(os.name == "posix"))
            try:
                proc.wait(timeout=ns.timeout_seconds)
                status = "passed" if proc.returncode == 0 else "failed"
                code = proc.returncode
            except subprocess.TimeoutExpired:
                status, code = "timeout", None
                if os.name == "posix":
                    try: os.killpg(proc.pid, signal.SIGTERM)
                    except ProcessLookupError: pass
                else:
                    proc.terminate()
                try:
                    proc.wait(timeout=2.0)
                except subprocess.TimeoutExpired:
                    if os.name == "posix":
                        try: os.killpg(proc.pid, signal.SIGKILL)
                        except ProcessLookupError: pass
                    else:
                        proc.kill()
                    proc.wait()
            out_f.seek(0); err_f.seek(0)
            stdout, stderr = out_f.read()[-12000:], err_f.read()[-12000:]
        rows.append({"file": str(file), "status": status,
                     "returncode": code, "elapsed_seconds": round(time.monotonic()-started, 3),
                     "stdout_tail": stdout, "stderr_tail": stderr})
        print(f"{status:7} {rows[-1]['elapsed_seconds']:8.3f}s {file}", flush=True)
    counts = {k: sum(r["status"] == k for r in rows)
              for k in ("passed", "failed", "timeout")}
    report = {"schema": "aether.test-diagnostics.v722", "runner": "one-file-per-subprocess",
              "timeout_seconds": ns.timeout_seconds, "test_file_count": len(rows),
              "counts": counts, "results": rows,
              "interpretation": "Diagnostic partition results; not a single full-suite run."}
    Path(ns.report).write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(json.dumps(counts, sort_keys=True))
    return 0 if counts["failed"] == 0 and counts["timeout"] == 0 else 2

if __name__ == "__main__":
    raise SystemExit(main())
