"""Fail-closed whole-phase wall-clock budget runner (v8.99).

This enforces a cap on one complete subprocess phase, not a per-decision cap.
It launches a new process session and terminates the process group on timeout.
Partial output is retained for diagnostics but never marked complete/valid.
"""
from __future__ import annotations
import os, signal, subprocess, time
from pathlib import Path
from typing import Sequence

def run_whole_phase(argv: Sequence[str], *, cwd: str | Path | None = None,
                    budget_seconds: float, env: dict | None = None,
                    poll_interval_seconds: float = 0.025) -> dict:
    if not argv or not all(isinstance(x, str) and x for x in argv):
        raise ValueError("argv must be a non-empty sequence of non-empty strings")
    if not (0.01 <= float(budget_seconds) <= 86400):
        raise ValueError("budget_seconds must be in [0.01,86400]")
    if not (0.001 <= float(poll_interval_seconds) <= 1.0):
        raise ValueError("poll_interval_seconds must be in [0.001,1]")
    started=time.monotonic()
    proc=subprocess.Popen(list(argv), cwd=str(cwd) if cwd is not None else None,
        env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        start_new_session=(os.name == "posix"), shell=False)
    timed_out=False
    try:
        stdout,stderr=proc.communicate(timeout=float(budget_seconds))
    except subprocess.TimeoutExpired as timeout_exc:
        timed_out=True
        partial_stdout=timeout_exc.output or ""
        partial_stderr=timeout_exc.stderr or ""
        if os.name == "posix":
            try: os.killpg(proc.pid, signal.SIGTERM)
            except ProcessLookupError: pass
        else:
            proc.terminate()
        try:
            stdout,stderr=proc.communicate(timeout=1.0)
        except subprocess.TimeoutExpired:
            if os.name == "posix":
                try: os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError: pass
            else:
                proc.kill()
            stdout,stderr=proc.communicate()
        if not stdout: stdout=partial_stdout
        if not stderr: stderr=partial_stderr
    elapsed=time.monotonic()-started
    completed=(not timed_out and proc.returncode == 0)
    return {
        "schema":"aether.whole_phase_budget_result.v899",
        "budget_scope":"whole_subprocess_phase",
        "budget_seconds":float(budget_seconds),
        "elapsed_wall_seconds":round(elapsed,6),
        "timed_out":timed_out,
        "returncode":proc.returncode,
        "completed":completed,
        "result_valid":completed,
        "partial_output_rejected":not completed,
        "stdout":stdout or "", "stderr":stderr or "",
        "argv":list(argv),
        "process_group_cleanup":"new_session_sigterm_then_sigkill" if os.name == "posix" else "direct_child_terminate_then_kill",
        "note":"Whole-phase cap only; this does not enforce a per-decision budget."
    }

def read_cgroup_v2_memory_peak_bytes(root: str | Path = "/sys/fs/cgroup") -> int | None:
    """Read cgroup-v2 memory.peak when available; unavailable is None, never zero."""
    path=Path(root)/"memory.peak"
    try:
        raw=path.read_text(encoding="ascii").strip()
        value=int(raw)
        return value if value >= 0 else None
    except (OSError, ValueError):
        return None
