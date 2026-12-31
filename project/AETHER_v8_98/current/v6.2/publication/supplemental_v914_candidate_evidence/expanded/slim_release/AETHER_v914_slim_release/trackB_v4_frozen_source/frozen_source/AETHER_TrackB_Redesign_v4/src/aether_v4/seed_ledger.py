"""One-shot, hash-checked seed ledger for Track B v4 confirmatory execution.

The module is deliberately not used by development runners. Tests use temporary
ledgers; the frozen confirmatory ledger remains entirely unused until an
explicit confirmatory run consumes a root.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile
from typing import Any


def seed_fingerprint(seed: int) -> str:
    return hashlib.sha256(str(int(seed)).encode("ascii")).hexdigest()


def _atomic_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, sort_keys=True)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp_name, path)
        try:
            dir_fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
        except OSError:
            # Some filesystems do not support directory fsync; the atomic
            # replacement itself still protects against partial JSON writes.
            pass
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


class SeedLedger:
    """Consume a registered root exactly once, with an exclusive lock file."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def read(self) -> dict[str, Any]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def consume(self, root_id: str, seed: int, run_id: str) -> dict[str, Any]:
        if not root_id or not run_id:
            raise ValueError("root_id and run_id must be non-empty")
        lock_path = self.path.with_suffix(self.path.suffix + ".lock")
        try:
            lock_fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError as exc:
            raise RuntimeError("seed ledger is locked by another process; do not bypass the lock") from exc
        try:
            os.write(lock_fd, f"pid={os.getpid()}\n".encode("ascii"))
            os.fsync(lock_fd)
            ledger = self.read()
            entries = ledger.get("entries", {})
            if root_id not in entries:
                raise KeyError(f"unregistered confirmatory root: {root_id}")
            entry = entries[root_id]
            if entry.get("status") != "unused":
                raise RuntimeError(f"confirmatory root already consumed or retired: {root_id}")
            if entry.get("seed_sha256") != seed_fingerprint(seed):
                raise ValueError(f"seed does not match registered root fingerprint: {root_id}")
            if entry.get("role") == "reserve":
                same_gate = [x for x in entries.values() if x.get("gate") == entry.get("gate")]
                retired_primaries = sum(x.get("role") == "primary" and x.get("status") == "retired" for x in same_gate)
                consumed_reserves = sum(x.get("role") == "reserve" and x.get("status") == "consumed" for x in same_gate)
                if consumed_reserves >= retired_primaries:
                    raise RuntimeError("reserve root is unavailable until a primary root in this gate is retired")
            entry["status"] = "consumed"
            entry["consumed_at_utc"] = datetime.now(timezone.utc).isoformat()
            entry["run_id"] = run_id
            ledger["entries"] = entries
            ledger["consumed_count"] = sum(x.get("status") == "consumed" for x in entries.values())
            _atomic_json(self.path, ledger)
            return dict(entry)
        finally:
            os.close(lock_fd)
            try:
                lock_path.unlink()
            except FileNotFoundError:
                pass

    def retire(self, root_id: str, reason: str, outcome_inspected: bool) -> dict[str, Any]:
        """Retire a primary root after an outcome-inspected interruption.

        A chunk with no inspected outcomes must be resumed, not retired. Reserve
        roots become eligible only after a primary root in that gate is retired.
        """
        if not root_id or not reason.strip():
            raise ValueError("root_id and a non-empty retirement reason are required")
        if not outcome_inspected:
            raise ValueError("uninspected interrupted chunks must be resumed, not retired")
        lock_path = self.path.with_suffix(self.path.suffix + ".lock")
        try:
            lock_fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError as exc:
            raise RuntimeError("seed ledger is locked by another process; do not bypass the lock") from exc
        try:
            os.write(lock_fd, f"pid={os.getpid()}\n".encode("ascii"))
            os.fsync(lock_fd)
            ledger = self.read()
            entries = ledger.get("entries", {})
            if root_id not in entries:
                raise KeyError(f"unregistered confirmatory root: {root_id}")
            entry = entries[root_id]
            if entry.get("role") != "primary":
                raise ValueError("only a primary root can be retired")
            if entry.get("status") != "unused":
                raise RuntimeError(f"root is already consumed or retired: {root_id}")
            entry["status"] = "retired"
            entry["retired_at_utc"] = datetime.now(timezone.utc).isoformat()
            entry["retirement_reason"] = reason.strip()
            entry["outcome_inspected"] = True
            ledger["entries"] = entries
            ledger["retired_count"] = sum(x.get("status") == "retired" for x in entries.values())
            _atomic_json(self.path, ledger)
            return dict(entry)
        finally:
            os.close(lock_fd)
            try:
                lock_path.unlink()
            except FileNotFoundError:
                pass

    def assert_all_unused(self) -> None:
        ledger = self.read()
        bad = [rid for rid, row in ledger.get("entries", {}).items() if row.get("status") != "unused"]
        if bad:
            raise RuntimeError(f"ledger has consumed/retired roots: {bad[:5]}")
