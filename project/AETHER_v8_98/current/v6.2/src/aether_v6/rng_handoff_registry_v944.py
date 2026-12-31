"""Process-shared uint32 handoff registry for AETHER v9.44.

SQLite transactions provide atomic uniqueness when all participating workers use
the same database file on a filesystem with SQLite locking semantics. This is
not a distributed multi-host uniqueness service.
"""
from __future__ import annotations

from dataclasses import dataclass
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any, Iterable


@dataclass(frozen=True)
class HandoffRegistration:
    manifest_sha256: str
    seed_uint32: int
    root_id: str
    role: str
    purpose: str


class SQLiteUInt32HandoffRegistry:
    """Atomically reject duplicate effective uint32 seeds across processes.

    Scope is one manifest hash and one shared SQLite database. The caller must
    ensure every process/worker uses the same database path. Do not place the
    database on a filesystem that does not provide reliable SQLite locks.
    """

    def __init__(self, database_path: str | os.PathLike[str], *, timeout_seconds: float = 30.0):
        path = Path(database_path).expanduser()
        if str(path) == ":memory:":
            raise ValueError("registry requires a file-backed SQLite database")
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        path.parent.mkdir(parents=True, exist_ok=True)
        self.database_path = str(path.resolve())
        self.timeout_seconds = float(timeout_seconds)
        self._initialize()

    def _connect(self):
        conn = sqlite3.connect(self.database_path, timeout=self.timeout_seconds,
                               isolation_level=None)
        conn.execute(f"PRAGMA busy_timeout={int(self.timeout_seconds * 1000)}")
        return conn

    def _initialize(self):
        with closing(self._connect()) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS rng_uint32_handoffs (
                    manifest_sha256 TEXT NOT NULL,
                    seed_uint32 INTEGER NOT NULL CHECK(seed_uint32 >= 0 AND seed_uint32 < 4294967296),
                    root_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    purpose TEXT NOT NULL,
                    process_id INTEGER NOT NULL,
                    UNIQUE(manifest_sha256, seed_uint32),
                    UNIQUE(manifest_sha256, root_id, purpose)
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_rng_handoffs_manifest
                ON rng_uint32_handoffs(manifest_sha256)
            """)

    def register(self, *, manifest_sha256: str, seed_uint32: int,
                 root_id: str, role: str, purpose: str) -> HandoffRegistration:
        return self.register_many((HandoffRegistration(
            manifest_sha256=manifest_sha256, seed_uint32=seed_uint32,
            root_id=root_id, role=role, purpose=purpose,
        ),))[0]

    def register_many(
        self, registrations: Iterable[HandoffRegistration],
    ) -> tuple[HandoffRegistration, ...]:
        """Atomically register a batch before any seed in it is returned."""
        rows = tuple(registrations)
        if not rows:
            return ()
        manifest_hashes: set[str] = set()
        seeds: set[int] = set()
        identities: set[tuple[str, str]] = set()
        for item in rows:
            if not isinstance(item, HandoffRegistration):
                raise TypeError("registrations must contain HandoffRegistration values")
            if not isinstance(item.manifest_sha256, str) or len(item.manifest_sha256) != 64:
                raise ValueError("manifest_sha256 must be a 64-character SHA-256 hex digest")
            try:
                int(item.manifest_sha256, 16)
            except ValueError as exc:
                raise ValueError("manifest_sha256 must be hexadecimal") from exc
            manifest_hashes.add(item.manifest_sha256)
            if isinstance(item.seed_uint32, bool) or not isinstance(item.seed_uint32, int):
                raise TypeError("seed_uint32 must be an integer, not bool")
            if not 0 <= item.seed_uint32 < 2**32:
                raise ValueError("seed_uint32 must be in [0, 2**32)")
            for name, value in (("root_id", item.root_id), ("role", item.role), ("purpose", item.purpose)):
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(f"{name} must be a non-empty string")
            if item.seed_uint32 in seeds:
                raise RuntimeError(f"uint32 collision within handoff batch: seed {item.seed_uint32}")
            seeds.add(item.seed_uint32)
            identity = (item.root_id, item.purpose)
            if identity in identities:
                raise RuntimeError(
                    f"duplicate RNG handoff identity within batch for root={item.root_id!r}, purpose={item.purpose!r}"
                )
            identities.add(identity)
        if len(manifest_hashes) != 1:
            raise ValueError("one atomic handoff batch must use exactly one manifest hash")
        manifest_sha256 = next(iter(manifest_hashes))

        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            try:
                for item in rows:
                    by_seed = conn.execute(
                        """SELECT root_id, role, purpose FROM rng_uint32_handoffs
                           WHERE manifest_sha256=? AND seed_uint32=?""",
                        (manifest_sha256, item.seed_uint32),
                    ).fetchone()
                    if by_seed:
                        raise RuntimeError(
                            f"uint32 collision within manifest {manifest_sha256[:12]}: "
                            f"seed {item.seed_uint32} already registered for root={by_seed[0]!r}, "
                            f"role={by_seed[1]!r}, purpose={by_seed[2]!r}"
                        )
                    by_identity = conn.execute(
                        """SELECT seed_uint32 FROM rng_uint32_handoffs
                           WHERE manifest_sha256=? AND root_id=? AND purpose=?""",
                        (manifest_sha256, item.root_id, item.purpose),
                    ).fetchone()
                    if by_identity:
                        raise RuntimeError(
                            f"duplicate RNG handoff identity for root={item.root_id!r}, "
                            f"purpose={item.purpose!r}"
                        )
                conn.executemany(
                    """INSERT INTO rng_uint32_handoffs
                       (manifest_sha256, seed_uint32, root_id, role, purpose, process_id)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    [(item.manifest_sha256, item.seed_uint32, item.root_id,
                      item.role, item.purpose, os.getpid()) for item in rows],
                )
            except sqlite3.IntegrityError as exc:
                raise RuntimeError("duplicate RNG handoff identity in registry batch") from exc
            conn.execute("COMMIT")
        except Exception:
            if conn.in_transaction:
                conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()
        return rows

    def audit_record(self, *, manifest_sha256: str | None = None) -> dict[str, Any]:
        with closing(self._connect()) as conn:
            if manifest_sha256 is None:
                rows = conn.execute(
                    """SELECT manifest_sha256, COUNT(*) FROM rng_uint32_handoffs
                       GROUP BY manifest_sha256 ORDER BY manifest_sha256"""
                ).fetchall()
                return {"backend": "sqlite", "database_path": self.database_path,
                        "scope": "shared_database_file_and_manifest_hash",
                        "counts_by_manifest": {h: int(n) for h, n in rows}}
            count = conn.execute(
                "SELECT COUNT(*) FROM rng_uint32_handoffs WHERE manifest_sha256=?",
                (manifest_sha256,),
            ).fetchone()[0]
            return {"backend": "sqlite", "database_path": self.database_path,
                    "scope": "shared_database_file_and_manifest_hash",
                    "manifest_sha256": manifest_sha256, "registered_handoffs": int(count)}
