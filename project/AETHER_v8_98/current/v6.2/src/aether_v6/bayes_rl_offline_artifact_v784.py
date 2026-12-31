"""Explicit offline-agent artifact lifecycle adapter (v7.84).

This is a safe JSON development adapter for AETHER's tabular reference agents.
It is NOT the BBRL C++ training binary, its serialization format, or parity
claim. The artifact stores only validated JSON-compatible model inputs and
configuration, never executable objects or pickle payloads.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
from typing import Any

SCHEMA = "aether.offline-agent-artifact.v784"


def _canonical(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def _finite_tree(value: Any, path: str = "root") -> None:
    if isinstance(value, bool) or value is None or isinstance(value, (str, int)):
        return
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"non-finite numeric value at {path}")
        return
    if isinstance(value, list):
        for i, item in enumerate(value):
            _finite_tree(item, f"{path}[{i}]")
        return
    if isinstance(value, dict):
        if any(not isinstance(k, str) for k in value):
            raise ValueError(f"non-string object key at {path}")
        for key, item in value.items():
            _finite_tree(item, f"{path}.{key}")
        return
    raise ValueError(f"unsupported value type at {path}: {type(value).__name__}")


@dataclass(frozen=True)
class OfflineArtifact:
    artifact_id: str
    algorithm_id: str
    payload: dict[str, Any]
    payload_sha256: str
    schema: str = SCHEMA

    def as_dict(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "artifact_id": self.artifact_id,
            "algorithm_id": self.algorithm_id,
            "payload": self.payload,
            "payload_sha256": self.payload_sha256,
            "lifecycle": {
                "offline_training": "development_adapter_export",
                "online_execution": "load_and_validate_then_instantiate",
                "author_bbrl_parity": False,
            },
        }


def export_offline_artifact(path: str | Path, *, artifact_id: str, algorithm_id: str,
                            payload: dict[str, Any]) -> OfflineArtifact:
    if not artifact_id or not algorithm_id:
        raise ValueError("artifact_id and algorithm_id must be non-empty")
    if not isinstance(payload, dict):
        raise ValueError("payload must be a JSON object")
    _finite_tree(payload)
    digest = hashlib.sha256(_canonical(payload)).hexdigest()
    artifact = OfflineArtifact(artifact_id, algorithm_id, payload, digest)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    envelope = artifact.as_dict()
    encoded = json.dumps(envelope, sort_keys=True, indent=2, allow_nan=False) + "\n"
    temp = target.with_suffix(target.suffix + ".tmp")
    temp.write_text(encoded, encoding="utf-8")
    temp.replace(target)
    return artifact


def load_offline_artifact(path: str | Path, *, expected_algorithm_id: str | None = None) -> OfflineArtifact:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    if raw.get("schema") != SCHEMA:
        raise ValueError("unsupported offline artifact schema")
    if expected_algorithm_id is not None and raw.get("algorithm_id") != expected_algorithm_id:
        raise ValueError("artifact algorithm_id mismatch")
    payload = raw.get("payload")
    if not isinstance(payload, dict):
        raise ValueError("artifact payload must be an object")
    _finite_tree(payload)
    actual = hashlib.sha256(_canonical(payload)).hexdigest()
    if actual != raw.get("payload_sha256"):
        raise ValueError("artifact payload checksum mismatch")
    lifecycle = raw.get("lifecycle", {})
    if lifecycle.get("author_bbrl_parity") is not False:
        raise ValueError("artifact provenance marker missing or invalid")
    return OfflineArtifact(
        artifact_id=str(raw.get("artifact_id", "")),
        algorithm_id=str(raw.get("algorithm_id", "")),
        payload=payload,
        payload_sha256=actual,
        schema=SCHEMA,
    )


class OfflineArtifactLifecycleV784:
    """Small state machine separating export, load, and online execution."""
    def __init__(self):
        self.state = "UNINITIALIZED"
        self.artifact: OfflineArtifact | None = None

    def offline_train_export(self, path: str | Path, *, artifact_id: str,
                             algorithm_id: str, payload: dict[str, Any]) -> OfflineArtifact:
        if self.state not in {"UNINITIALIZED", "EXPORTED", "LOADED"}:
            raise RuntimeError(f"cannot export from state {self.state}")
        self.artifact = export_offline_artifact(
            path, artifact_id=artifact_id, algorithm_id=algorithm_id, payload=payload
        )
        self.state = "EXPORTED"
        return self.artifact

    def load_for_online(self, path: str | Path, *, expected_algorithm_id: str) -> OfflineArtifact:
        self.artifact = load_offline_artifact(path, expected_algorithm_id=expected_algorithm_id)
        self.state = "LOADED"
        return self.artifact

    def mark_online_started(self) -> None:
        if self.state != "LOADED":
            raise RuntimeError("online execution requires a validated loaded artifact")
        self.state = "ONLINE_STARTED"
