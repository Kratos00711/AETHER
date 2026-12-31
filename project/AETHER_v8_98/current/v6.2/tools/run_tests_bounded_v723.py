#!/usr/bin/env python3
"""Resumable bounded pytest diagnostics (v7.23).

Each test file runs in its own process group. A JSON checkpoint is atomically
rewritten after every file, so an outer-session interruption cannot discard
completed results. This is diagnostic partitioning, not a single suite run.
"""
from __future__ import annotations
import argparse, json, os, signal, subprocess, sys, tempfile, time
from pathlib import Path


def _atomic_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2, sort_keys=True)
            stream.write("\n"); stream.flush(); os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)


def _run_one(file: Path, *, root: Path, timeout: float, pytest_args: list[str]) -> dict:
    cmd = [sys.executable, "-m", "pytest", "-q", str(file), *pytest_args]
    started = time.monotonic()
    child_env = os.environ.copy()
    source_root = str(root / "src")
    child_env["PYTHONPATH"] = source_root + (os.pathsep + child_env["PYTHONPATH"] if child_env.get("PYTHONPATH") else "")
    with tempfile.TemporaryFile(mode="w+t", encoding="utf-8") as out, tempfile.TemporaryFile(mode="w+t", encoding="utf-8") as err:
        proc = subprocess.Popen(cmd, cwd=root, env=child_env, stdout=out, stderr=err, text=True,
                                start_new_session=(os.name == "posix"))
        try:
            proc.wait(timeout=timeout)
            status, code = ("passed", proc.returncode) if proc.returncode == 0 else ("failed", proc.returncode)
        except subprocess.TimeoutExpired:
            status, code = "timeout", None
            if os.name == "posix":
                try: os.killpg(proc.pid, signal.SIGTERM)
                except ProcessLookupError: pass
            else: proc.terminate()
            try: proc.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                if os.name == "posix":
                    try: os.killpg(proc.pid, signal.SIGKILL)
                    except ProcessLookupError: pass
                else: proc.kill()
                proc.wait()
        out.seek(0); err.seek(0)
        stdout, stderr = out.read()[-12000:], err.read()[-12000:]
    return {"file": str(file), "status": status, "returncode": code,
            "elapsed_seconds": round(time.monotonic() - started, 3),
            "stdout_tail": stdout, "stderr_tail": stderr}


def _summary(rows: list[dict]) -> dict:
    counts = {key: sum(row["status"] == key for row in rows) for key in ("passed", "failed", "timeout")}
    slowest = sorted(rows, key=lambda row: row["elapsed_seconds"], reverse=True)[:10]
    return {"counts": counts, "slowest_files": [
        {"file": row["file"], "status": row["status"], "elapsed_seconds": row["elapsed_seconds"]}
        for row in slowest]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--test-dir", default="tests")
    ap.add_argument("--timeout-seconds", type=float, default=120.0)
    ap.add_argument("--report", default="test_diagnostics_v723.json")
    ap.add_argument("--max-files", type=int, default=0, help="0 means all remaining files")
    ap.add_argument("--start-index", type=int, default=0)
    ap.add_argument("--resume", action="store_true", help="skip files already recorded in report")
    ap.add_argument("--pytest-arg", action="append", default=[])
    ns = ap.parse_args()
    if ns.timeout_seconds <= 0 or ns.start_index < 0 or ns.max_files < 0:
        ap.error("timeout must be positive; indices and max-files must be nonnegative")
    root = Path.cwd(); files = sorted(Path(ns.test_dir).glob("test_*.py"))
    if not files: ap.error(f"no test_*.py files found in {ns.test_dir}")
    report_path = Path(ns.report)
    prior = json.loads(report_path.read_text(encoding="utf-8")) if ns.resume and report_path.exists() else {}
    rows = list(prior.get("results", []))
    completed = {row["file"] for row in rows}
    candidates = files[ns.start_index:]
    if ns.resume: candidates = [file for file in candidates if str(file) not in completed]
    if ns.max_files: candidates = candidates[:ns.max_files]
    meta = {"schema": "aether.test-diagnostics.v723", "runner": "resumable-one-file-per-process-group",
            "timeout_seconds": ns.timeout_seconds, "test_file_count_discovered": len(files),
            "pytest_args": ns.pytest_arg, "results": rows,
            "interpretation": "Checkpointed diagnostic partitions; not a single full-suite run."}
    _atomic_json(report_path, {**meta, **_summary(rows)})
    for index, file in enumerate(candidates, 1):
        row = _run_one(file, root=root, timeout=ns.timeout_seconds, pytest_args=ns.pytest_arg)
        rows.append(row); meta["results"] = rows
        _atomic_json(report_path, {**meta, **_summary(rows)})
        print(f"{row['status']:7} {row['elapsed_seconds']:8.3f}s {file} [{index}/{len(candidates)}]", flush=True)
    summary = _summary(rows); print(json.dumps(summary["counts"], sort_keys=True))
    return 0 if summary["counts"]["failed"] == 0 and summary["counts"]["timeout"] == 0 else 2

if __name__ == "__main__":
    raise SystemExit(main())
