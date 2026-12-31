"""Verify retained P5 fixed-budget source snapshot against immutable chunks."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNAP = ROOT / "archive/phase5_source_snapshot"
CHUNKS = ROOT / "results/phase5/dev_chunks_final"
FILES = {
    "allocator.py": "src/triage/planners/allocator.py",
    "triage_policy.py": "src/triage/planners/triage_policy.py",
    "arena_n.py": "src/triage/envs/arena_n.py",
    "run_phase5_allocator_validation.py": "src/triage/experiments/run_phase5_allocator_validation.py",
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify() -> dict:
    chunk_paths = sorted(CHUNKS.glob("*.json"))
    if not chunk_paths:
        raise RuntimeError("No fixed-budget P5 chunks found")
    metadata = [json.loads(p.read_text(encoding="utf-8"))["metadata"] for p in chunk_paths]
    expected_maps = {tuple(sorted(m["source_sha256"].items())) for m in metadata}
    expected_configs = {m["config_sha256"] for m in metadata}
    if len(expected_maps) != 1 or len(expected_configs) != 1:
        raise RuntimeError("P5 chunks do not share one homogeneous source/config snapshot")
    expected = dict(next(iter(expected_maps)))
    observed = {key: sha(SNAP / rel) for key, rel in FILES.items()}
    if observed != expected:
        raise RuntimeError(f"P5 source snapshot mismatch: expected={expected}, observed={observed}")
    config_path = SNAP / "configs/phase5/global_allocator.yaml"
    config_hash = sha(config_path)
    expected_config = next(iter(expected_configs))
    if config_hash != expected_config:
        raise RuntimeError(f"P5 config snapshot mismatch: {config_hash} != {expected_config}")
    return {
        "status": "PASS", "chunk_count": len(chunk_paths),
        "source_sha256": observed, "config_sha256": config_hash,
        "current_worktree_source_differs": True,
        "note": "The snapshot preserves the exact fixed-budget P5 source/config hashes used by the immutable chunks. It is separate from the current source tree, which now contains later approved CRR/KG API changes.",
    }


if __name__ == "__main__":
    result = verify()
    manifest = SNAP / "P5_SOURCE_SNAPSHOT_VERIFICATION.json"
    manifest.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
