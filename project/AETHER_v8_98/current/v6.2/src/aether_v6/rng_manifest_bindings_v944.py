"""Thread-safe manifest RNG bindings with process-shared collision accounting (v9.44)."""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import threading
from typing import Any
import numpy as np

from .rng_manifest_service_v942 import ManifestBoundRNGService
from .rng_handoff_registry_v944 import HandoffRegistration, SQLiteUInt32HandoffRegistry


@dataclass
class ManifestRNGBindingsV944:
    """v9.44 bindings; service issuance is serialized per process.

    The SQLite registry extends collision detection across processes that share
    the same manifest hash and database file. It does not prove uniqueness
    across hosts using different databases or unsupported network filesystems.
    """
    service: ManifestBoundRNGService
    registry: SQLiteUInt32HandoffRegistry
    _legacy_seeds: set[int] = field(default_factory=set)
    _handoffs: list[dict[str, Any]] = field(default_factory=list)
    _bulk_handoffs: list[dict[str, Any]] = field(default_factory=list)
    _lock: Any = field(default_factory=threading.RLock, repr=False)

    @property
    def handoff_scope(self) -> str:
        return "shared_sqlite_manifest_registry"

    def generator(self, *, root_id: str, role: str, purpose: str):
        with self._lock:
            return self.service.issue(root_id=root_id, role=role, purpose=purpose)

    def uint32_seed(self, *, root_id: str, role: str, purpose: str):
        with self._lock:
            rng, record = self.service.issue(root_id=root_id, role=role, purpose=purpose)
            seed = int(rng.integers(0, 2**32, dtype=np.uint32))
            # Durable/atomic registration occurs before the seed is returned
            # to the legacy policy API.
            self.registry.register(
                manifest_sha256=self.service.manifest_sha256,
                seed_uint32=seed, root_id=root_id, role=role, purpose=purpose,
            )
            if seed in self._legacy_seeds:
                raise RuntimeError(f"local uint32 seed collision: {seed}")
            self._legacy_seeds.add(seed)
            handoff = {**record, "seed_uint32": seed,
                       "handoff_scope": "shared_sqlite_manifest_registry"}
            self._handoffs.append(handoff)
            return seed, handoff

    def register_derived_uint32_seed(self, *, seed_uint32: int, root_id: str,
                                     role: str, purpose: str):
        """Register a deterministic child seed before an integer-seeded API uses it."""
        with self._lock:
            if isinstance(seed_uint32, bool) or not isinstance(seed_uint32, int):
                raise TypeError("seed_uint32 must be an integer, not bool")
            self.registry.register(
                manifest_sha256=self.service.manifest_sha256,
                seed_uint32=seed_uint32, root_id=root_id, role=role, purpose=purpose,
            )
            if seed_uint32 in self._legacy_seeds:
                raise RuntimeError(f"local uint32 seed collision: {seed_uint32}")
            self._legacy_seeds.add(seed_uint32)
            record={"manifest_sha256":self.service.manifest_sha256,
                    "root_id":root_id,"role":role,"purpose":purpose,
                    "seed_uint32":seed_uint32,
                    "handoff_scope":self.handoff_scope,
                    "lineage_kind":"derived_child_seed"}
            self._handoffs.append(record)
            return record

    def uint32_seeds(self, *, root_id: str, role: str, purpose: str, count: int):
        """Issue and atomically register a finite-width seed batch.

        The database commit completes before the returned seed list can reach a
        legacy API. Per-item purposes retain the batch parent purpose while
        satisfying the registry's unique handoff-identity constraint.
        """
        if isinstance(count, bool) or not isinstance(count, int) or count < 1:
            raise ValueError("count must be a positive integer")
        with self._lock:
            rng, record = self.service.issue(root_id=root_id, role=role, purpose=purpose)
            values = [int(x) for x in rng.integers(0, 2**32, size=count, dtype=np.uint32)]
            if len(set(values)) != len(values):
                raise RuntimeError("uint32 collision within generated handoff batch")
            if any(value in self._legacy_seeds for value in values):
                raise RuntimeError("local uint32 seed collision across handoff batches")
            digest = hashlib.sha256(
                b"".join(int(x).to_bytes(4, "little", signed=False) for x in values)
            ).hexdigest()
            rows = [
                HandoffRegistration(
                    manifest_sha256=self.service.manifest_sha256,
                    seed_uint32=value, root_id=root_id, role=role,
                    purpose=f"{purpose}::seed-{index}",
                )
                for index, value in enumerate(values)
            ]
            self.registry.register_many(rows)
            self._legacy_seeds.update(values)
            handoff = {
                **record, "seed_count": len(values),
                "seed_batch_sha256": digest,
                "registry_purpose_template": f"{purpose}::seed-<index>",
                "handoff_scope": self.handoff_scope,
            }
            self._bulk_handoffs.append(handoff)
            return values, handoff

    def audit_record(self):
        return {
            "service": self.service.audit_record(),
            "legacy_uint32_handoff_count": len(self._legacy_seeds),
            "legacy_uint32_handoffs": list(self._handoffs),
            "bulk_uint32_handoffs": list(self._bulk_handoffs),
            "collision_registry": self.registry.audit_record(
                manifest_sha256=self.service.manifest_sha256),
            "collision_scope": "process_shared_for_workers_using_same_sqlite_database_and_manifest",
        }
