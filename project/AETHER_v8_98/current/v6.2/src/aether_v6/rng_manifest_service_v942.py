"""Manifest-bound RNG service (v9.42).

The service consumes only predeclared roots from an approved frozen manifest.
It never creates root seeds, discovers seed pools, or authorizes execution.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
from typing import Any
import numpy as np

from .confirmatory_manifest_guard_v938 import (
    ManifestValidationError, validate_frozen_confirmatory_manifest,
)

ALLOWED_ROLES = frozenset({
    "environment", "potential_outcomes", "policy", "optimizer",
    "bootstrap", "diagnostic", "evaluation", "validation", "test",
})


def _canonical_hash(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


@dataclass
class ManifestBoundRNGService:
    """Deterministic role-scoped streams rooted only in approved manifest rows."""
    manifest_id: str
    manifest_sha256: str
    protocol_sha256: str
    _roots: dict[str, np.random.SeedSequence]
    _root_roles: dict[str, str]
    _spawn_counts: dict[str, int] = field(default_factory=dict)
    _issued: list[dict[str, Any]] = field(default_factory=list)
    _purposes: set[tuple[str, str]] = field(default_factory=set)

    @classmethod
    def from_frozen_manifest(
        cls, manifest: dict[str, Any], *, manifest_id: str,
        approved_manifest_sha256: str, expected_protocol_sha256: str,
        forbidden_seed_values, stage2_gate: dict[str, Any],
    ) -> "ManifestBoundRNGService":
        rows = validate_frozen_confirmatory_manifest(
            manifest, manifest_id=manifest_id,
            approved_manifest_sha256=approved_manifest_sha256,
            expected_protocol_sha256=expected_protocol_sha256,
            forbidden_seed_values=forbidden_seed_values,
            stage2_gate=stage2_gate,
        )
        roots: dict[str, np.random.SeedSequence] = {}
        roles: dict[str, str] = {}
        for row in rows:
            role = row.get("rng_role", row.get("stream_role"))
            if role not in ALLOWED_ROLES:
                raise ManifestValidationError(f"Unsupported RNG role: {role!r}")
            rid = row["root_id"]
            roots[rid] = np.random.SeedSequence(row["seed"])
            roles[rid] = role
        return cls(
            manifest_id=manifest_id,
            manifest_sha256=approved_manifest_sha256,
            protocol_sha256=expected_protocol_sha256,
            _roots=roots, _root_roles=roles,
        )

    def issue(self, *, root_id: str, role: str, purpose: str) -> tuple[np.random.Generator, dict[str, Any]]:
        """Issue a child generator for a declared root/role and unique purpose."""
        if root_id not in self._roots:
            raise KeyError(f"root_id is not present in approved manifest: {root_id}")
        if role not in ALLOWED_ROLES or self._root_roles[root_id] != role:
            raise ValueError("requested role does not match manifest root role")
        if not isinstance(purpose, str) or not purpose.strip():
            raise ValueError("purpose must be a non-empty string")
        key = (root_id, purpose)
        if key in self._purposes:
            raise RuntimeError("RNG purpose already issued for this manifest root")
        parent = self._roots[root_id]
        child_index = parent.n_children_spawned
        child = parent.spawn(1)[0]
        self._purposes.add(key)
        self._spawn_counts[root_id] = self._spawn_counts.get(root_id, 0) + 1
        record = {
            "manifest_id": self.manifest_id,
            "manifest_sha256": self.manifest_sha256,
            "protocol_sha256": self.protocol_sha256,
            "root_id": root_id, "role": role, "purpose": purpose,
            "entropy": child.entropy if isinstance(child.entropy, int) else list(child.entropy),
            "spawn_key": list(child.spawn_key), "pool_size": int(child.pool_size),
            "parent_child_index": int(child_index),
            "bit_generator": "numpy.random.PCG64",
        }
        self._issued.append(record)
        return np.random.default_rng(child), record

    def audit_record(self) -> dict[str, Any]:
        return {
            "manifest_id": self.manifest_id,
            "manifest_sha256": self.manifest_sha256,
            "protocol_sha256": self.protocol_sha256,
            "issued_stream_count": len(self._issued),
            "issued_streams": [dict(x) for x in self._issued],
            "spawn_counts_by_root": dict(self._spawn_counts),
            "root_roles": dict(self._root_roles),
        }
