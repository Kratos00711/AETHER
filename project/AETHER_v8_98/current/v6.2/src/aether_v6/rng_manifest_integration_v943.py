"""Manifest RNG integration adapters (v9.43).

Role-specific adapters for legacy seed-taking APIs. This module never creates
root seeds; all streams must be issued by ManifestBoundRNGService.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
import numpy as np

from .rng_manifest_service_v942 import ManifestBoundRNGService


@dataclass
class ManifestRNGBindings:
    service: ManifestBoundRNGService
    _legacy_seeds: set[int] = field(default_factory=set)
    _handoffs: list[dict[str, Any]] = field(default_factory=list)

    def generator(self, *, root_id: str, role: str, purpose: str):
        return self.service.issue(root_id=root_id, role=role, purpose=purpose)

    def uint32_seed(self, *, root_id: str, role: str, purpose: str) -> tuple[int, dict[str, Any]]:
        rng, record = self.generator(root_id=root_id, role=role, purpose=purpose)
        seed = int(rng.integers(0, 2**32, dtype=np.uint32))
        if seed in self._legacy_seeds:
            raise RuntimeError(f"32-bit seed collision across manifest-bound handoffs: {seed}")
        self._legacy_seeds.add(seed)
        handoff = {**record, "seed_uint32": seed, "handoff_scope": "bindings_instance"}
        self._handoffs.append(handoff)
        return seed, handoff

    def audit_record(self) -> dict[str, Any]:
        return {"service": self.service.audit_record(),
                "legacy_uint32_handoff_count": len(self._handoffs),
                "legacy_uint32_handoffs": list(self._handoffs),
                "collision_scope": "single_bindings_instance_only"}


def issue_optimizer_rng(bindings: ManifestRNGBindings, root_id: str, purpose: str):
    return bindings.generator(root_id=root_id, role="optimizer", purpose=purpose)


def issue_bootstrap_rng(bindings: ManifestRNGBindings, root_id: str, purpose: str):
    return bindings.generator(root_id=root_id, role="bootstrap", purpose=purpose)


def issue_diagnostic_rng(bindings: ManifestRNGBindings, root_id: str, purpose: str):
    return bindings.generator(root_id=root_id, role="diagnostic", purpose=purpose)


def issue_evaluation_rng(bindings: ManifestRNGBindings, root_id: str, purpose: str):
    return bindings.generator(root_id=root_id, role="evaluation", purpose=purpose)
