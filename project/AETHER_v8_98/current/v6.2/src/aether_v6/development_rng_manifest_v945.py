"""Development-only RNG service for caller-supplied synthetic manifests.

This service accepts only fixed, explicitly supplied synthetic roots. It never
generates roots, approves confirmatory manifests, or authorizes experiments.
Use ``ManifestBoundRNGService`` for frozen, gate-approved manifests.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
import threading
from typing import Any

import numpy as np

from .rng_manifest_service_v942 import ALLOWED_ROLES


def canonical_development_manifest_sha256(manifest: dict[str, Any]) -> str:
    """Hash the complete caller-supplied manifest using canonical JSON."""
    raw = json.dumps(
        manifest, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


@dataclass
class DevelopmentManifestBoundRNGServiceV945:
    """Deterministic role-scoped streams for synthetic development checks."""

    manifest_id: str
    manifest_sha256: str
    protocol_sha256: str
    _roots: dict[str, np.random.SeedSequence]
    _root_roles: dict[str, str]
    _spawn_counts: dict[str, int] = field(default_factory=dict)
    _issued: list[dict[str, Any]] = field(default_factory=list)
    _purposes: set[tuple[str, str]] = field(default_factory=set)
    _lock: Any = field(default_factory=threading.RLock, repr=False)

    @classmethod
    def from_synthetic_manifest(
        cls,
        manifest: dict[str, Any],
        *,
        expected_manifest_sha256: str,
        expected_protocol_sha256: str,
    ) -> "DevelopmentManifestBoundRNGServiceV945":
        if not isinstance(manifest, dict):
            raise TypeError("development manifest must be a dictionary")
        required = {
            "schema", "classification", "execution_stage", "manifest_id",
            "protocol_sha256", "confirmatory_authorization", "seed_source", "roots",
        }
        if set(manifest) != required:
            raise ValueError("development manifest fields do not match the required schema")
        if manifest["schema"] != "aether.synthetic-development-rng-manifest.v1":
            raise ValueError("unsupported development manifest schema")
        if manifest["classification"] != "development_synthetic_only":
            raise ValueError("only development_synthetic_only manifests are accepted")
        if manifest["execution_stage"] != "development":
            raise ValueError("development manifest execution_stage must be development")
        if manifest["confirmatory_authorization"] is not False:
            raise ValueError("synthetic development manifests cannot authorize confirmatory work")
        if manifest["seed_source"] != "caller_supplied_fixed_synthetic_values":
            raise ValueError("development roots must be caller-supplied fixed synthetic values")
        for field_name in ("manifest_id", "protocol_sha256"):
            value = manifest[field_name]
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field_name} must be a non-empty string")
        for name, value in (
            ("expected_manifest_sha256", expected_manifest_sha256),
            ("expected_protocol_sha256", expected_protocol_sha256),
        ):
            if (not isinstance(value, str) or len(value) != 64
                    or any(ch not in "0123456789abcdef" for ch in value)):
                raise ValueError(f"{name} must be a lowercase SHA-256 digest")
        if manifest["protocol_sha256"] != expected_protocol_sha256:
            raise ValueError("development manifest protocol hash mismatch")
        actual_hash = canonical_development_manifest_sha256(manifest)
        if actual_hash != expected_manifest_sha256:
            raise ValueError("development manifest content hash mismatch")

        rows = manifest["roots"]
        if not isinstance(rows, list) or not rows:
            raise ValueError("development manifest roots must be a non-empty list")
        roots: dict[str, np.random.SeedSequence] = {}
        roles: dict[str, str] = {}
        root_seed_values: set[int] = set()
        for row in rows:
            if not isinstance(row, dict) or set(row) != {"root_id", "rng_role", "seed"}:
                raise ValueError("each root must contain exactly root_id, rng_role, and seed")
            root_id, role, seed = row["root_id"], row["rng_role"], row["seed"]
            if not isinstance(root_id, str) or not root_id.strip():
                raise ValueError("root_id must be a non-empty string")
            if root_id in roots:
                raise ValueError("development manifest root IDs must be unique")
            if not isinstance(role, str) or role not in ALLOWED_ROLES:
                raise ValueError(f"unsupported RNG role: {role!r}")
            if (isinstance(seed, bool) or not isinstance(seed, int)
                    or not 0 <= seed < 2**64):
                raise ValueError("synthetic root seeds must be integers in [0, 2**64)")
            if seed in root_seed_values:
                raise ValueError("synthetic root seed values must be unique across roles")
            roots[root_id] = np.random.SeedSequence(seed)
            roles[root_id] = role
            root_seed_values.add(seed)

        return cls(
            manifest_id=manifest["manifest_id"], manifest_sha256=actual_hash,
            protocol_sha256=expected_protocol_sha256, _roots=roots, _root_roles=roles,
        )

    def issue(self, *, root_id: str, role: str, purpose: str):
        """Issue one deterministic child stream for a declared synthetic root."""
        with self._lock:
            if root_id not in self._roots:
                raise KeyError(f"root_id is not present in development manifest: {root_id}")
            if role not in ALLOWED_ROLES or self._root_roles[root_id] != role:
                raise ValueError("requested role does not match development manifest root role")
            if not isinstance(purpose, str) or not purpose.strip():
                raise ValueError("purpose must be a non-empty string")
            key = (root_id, purpose)
            if key in self._purposes:
                raise RuntimeError("RNG purpose already issued for this development manifest root")
            parent = self._roots[root_id]
            child_index = parent.n_children_spawned
            child = parent.spawn(1)[0]
            self._purposes.add(key)
            self._spawn_counts[root_id] = self._spawn_counts.get(root_id, 0) + 1
            record = {
                "classification": "development_synthetic_only",
                "execution_stage": "development",
                "manifest_id": self.manifest_id,
                "manifest_sha256": self.manifest_sha256,
                "protocol_sha256": self.protocol_sha256,
                "root_id": root_id,
                "role": role,
                "purpose": purpose,
                "entropy": child.entropy if isinstance(child.entropy, int) else list(child.entropy),
                "spawn_key": list(child.spawn_key),
                "pool_size": int(child.pool_size),
                "parent_child_index": int(child_index),
                "bit_generator": "numpy.random.PCG64",
            }
            self._issued.append(record)
            return np.random.default_rng(child), dict(record)

    def audit_record(self) -> dict[str, Any]:
        with self._lock:
            return {
                "classification": "development_synthetic_only",
                "execution_stage": "development",
                "confirmatory_authorization": False,
                "manifest_id": self.manifest_id,
                "manifest_sha256": self.manifest_sha256,
                "protocol_sha256": self.protocol_sha256,
                "issued_stream_count": len(self._issued),
                "issued_streams": [dict(row) for row in self._issued],
                "spawn_counts_by_root": dict(self._spawn_counts),
                "root_roles": dict(self._root_roles),
            }
