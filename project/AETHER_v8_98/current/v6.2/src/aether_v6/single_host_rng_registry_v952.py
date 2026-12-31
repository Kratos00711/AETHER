"""Canonical local-disk RNG registry for the single-laptop study scope.

This helper intentionally supports Windows local fixed/removable volumes only.
It rejects UNC and mapped network drives so SQLite locking is never assumed
across a network filesystem. Multi-host studies require a different backend.
"""
from __future__ import annotations

import ctypes
import os
from pathlib import Path

from .rng_handoff_registry_v944 import SQLiteUInt32HandoffRegistry


def _windows_drive_type(path: Path) -> int:
    if os.name != "nt":
        raise OSError("single-host registry helper currently requires Windows")
    anchor = path.resolve().anchor
    if not anchor or anchor.startswith("\\\\"):
        raise ValueError("registry directory must be on a local Windows volume")
    get_drive_type = ctypes.windll.kernel32.GetDriveTypeW
    get_drive_type.argtypes = [ctypes.c_wchar_p]
    get_drive_type.restype = ctypes.c_uint
    return int(get_drive_type(anchor))


def single_host_registry_path(*, local_app_data: str | os.PathLike[str] | None = None) -> Path:
    """Return persistent per-user registry path; reject network storage.

    `local_app_data` exists for tests and must still resolve to a local volume.
    The default is `%LOCALAPPDATA%\\AETHER\\RNGRegistry\\handoffs.sqlite3`.
    """
    if local_app_data is None:
        configured = os.environ.get("LOCALAPPDATA")
        if not configured:
            raise ValueError("LOCALAPPDATA is not configured")
        base = Path(configured)
    else:
        base = Path(local_app_data)
    resolved = base.expanduser().resolve()
    drive_type = _windows_drive_type(resolved)
    # DRIVE_REMOVABLE=2, DRIVE_FIXED=3. Network, unknown, optical and RAM
    # volumes are rejected because they do not meet the persistence contract.
    if drive_type not in (2, 3):
        raise ValueError(f"registry must be on a persistent local volume; GetDriveTypeW={drive_type}")
    path = (resolved / "AETHER" / "RNGRegistry" / "handoffs.sqlite3").resolve()
    if not path.is_relative_to(resolved):
        raise ValueError("registry path escaped the local application-data directory")
    return path


def open_single_host_rng_registry(*, local_app_data: str | os.PathLike[str] | None = None) -> SQLiteUInt32HandoffRegistry:
    """Open the canonical per-user file-backed registry; never resets history."""
    return SQLiteUInt32HandoffRegistry(single_host_registry_path(local_app_data=local_app_data))
