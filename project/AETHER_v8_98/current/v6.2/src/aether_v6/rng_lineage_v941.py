"""Explicit SeedSequence lineage helpers for AETHER v9.41.

This module does not create confirmatory roots or authorize experiments. It
records deterministic child lineage and guards legacy uint32 handoffs.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
import numpy as np


def seedsequence_record(ss: np.random.SeedSequence, *, role: str) -> dict[str, Any]:
    """Return JSON-safe lineage metadata without collapsing to a seed integer."""
    return {
        "role": str(role),
        "entropy": ss.entropy if isinstance(ss.entropy, (int, str)) else list(ss.entropy),
        "spawn_key": list(ss.spawn_key),
        "pool_size": int(ss.pool_size),
        "n_children_spawned": int(ss.n_children_spawned),
        "bit_generator": "numpy.random.SeedSequence",
    }


@dataclass
class UInt32HandoffRegistry:
    """Detect duplicate legacy 32-bit handoffs across named RNG roles."""
    seen: dict[int, str] = field(default_factory=dict)

    def register(self, value: int, *, role: str) -> int:
        if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)):
            raise TypeError("legacy seed handoff must be an integer")
        value = int(value)
        if not 0 <= value < 2**32:
            raise ValueError("legacy seed handoff must be in [0, 2**32)")
        previous = self.seen.get(value)
        if previous is not None:
            raise RuntimeError(
                f"uint32 seed collision {value}: role {role!r} duplicates {previous!r}"
            )
        self.seen[value] = str(role)
        return value


def child_uint32(parent: np.random.SeedSequence, *, role: str,
                 registry: UInt32HandoffRegistry) -> tuple[int, dict[str, Any]]:
    """Spawn one named child, retain full lineage, and guard its legacy handoff."""
    child = parent.spawn(1)[0]
    value = int(child.generate_state(1, dtype=np.uint32)[0])
    registry.register(value, role=role)
    return value, seedsequence_record(child, role=role)
