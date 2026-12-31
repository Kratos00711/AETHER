"""Fail-closed validation contract for a future confirmatory launcher.

This module validates a pre-frozen manifest; it deliberately contains no RNG,
seed-generation, experiment-execution, or filesystem-discovery code.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any, Iterable


class ManifestValidationError(ValueError):
    pass


def canonical_sha256(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def validate_frozen_confirmatory_manifest(
    manifest: dict[str, Any],
    *,
    manifest_id: str,
    approved_manifest_sha256: str,
    expected_protocol_sha256: str,
    forbidden_seed_values: Iterable[int],
    stage2_gate: dict[str, Any],
) -> tuple[dict[str, Any], ...]:
    """Return validated roots or raise before a caller can execute anything."""
    if stage2_gate.get("decision") != "STAGE_2_FROZEN":
        raise ManifestValidationError("Stage 2 gate is not frozen")
    if stage2_gate.get("stage3_authorized") is not True:
        raise ManifestValidationError("Stage 3 is not explicitly authorized")
    if stage2_gate.get("confirmatory_seed_generation_authorized") is not True:
        raise ManifestValidationError("Confirmatory seed generation is not authorized")
    if manifest.get("classification") != "frozen_confirmatory_seed_manifest":
        raise ManifestValidationError("Manifest is not classified as frozen confirmatory")
    if manifest.get("manifest_id") != manifest_id or not manifest_id:
        raise ManifestValidationError("Manifest ID mismatch")
    if manifest.get("protocol_sha256") != expected_protocol_sha256:
        raise ManifestValidationError("Protocol hash mismatch")
    if manifest.get("status") != "frozen_unused":
        raise ManifestValidationError("Manifest is not frozen and unused")

    # Hash the manifest exactly as supplied, excluding only the self-hash field.
    hash_payload = {k: v for k, v in manifest.items() if k != "manifest_sha256"}
    if canonical_sha256(hash_payload) != approved_manifest_sha256:
        raise ManifestValidationError("Manifest content hash mismatch")
    if manifest.get("manifest_sha256") != approved_manifest_sha256:
        raise ManifestValidationError("Embedded manifest hash mismatch")

    roots = manifest.get("roots")
    if not isinstance(roots, list) or not roots:
        raise ManifestValidationError("Manifest roots must be a non-empty list")
    seen_ids: set[str] = set()
    seen_seeds: set[int] = set()
    forbidden = {int(x) for x in forbidden_seed_values}
    accepted: list[dict[str, Any]] = []
    for row in roots:
        if not isinstance(row, dict):
            raise ManifestValidationError("Every root entry must be an object")
        rid, role, seed, status = row.get("root_id"), row.get("role"), row.get("seed"), row.get("status")
        if not isinstance(rid, str) or not rid or rid in seen_ids:
            raise ManifestValidationError("Root IDs must be non-empty and unique")
        if role not in {"primary", "reserve"}:
            raise ManifestValidationError("Root role must be primary or reserve")
        if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
            raise ManifestValidationError("Root seed must be a non-negative integer")
        if status != "unused":
            raise ManifestValidationError("Every confirmatory root must remain unused")
        if seed in seen_seeds:
            raise ManifestValidationError("Duplicate seed within confirmatory manifest")
        if seed in forbidden:
            raise ManifestValidationError("Confirmatory seed overlaps a forbidden historical/development/pilot value")
        seen_ids.add(rid)
        seen_seeds.add(seed)
        accepted.append(dict(row))
    if manifest.get("root_count") != len(accepted):
        raise ManifestValidationError("Declared root count does not match manifest")
    if manifest.get("unique_seed_count") != len(seen_seeds):
        raise ManifestValidationError("Declared unique seed count does not match manifest")
    return tuple(accepted)
