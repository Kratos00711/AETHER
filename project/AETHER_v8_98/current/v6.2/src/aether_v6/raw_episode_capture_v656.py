"""Auditable, streaming persistence for AETHER episode-level evaluation data.

This module does not run simulations. It validates and writes records supplied
by an explicitly approved development or confirmatory collection process.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import sqlite3
import tempfile
from typing import Any, Iterable, Mapping

import numpy as np

SCHEMA_VERSION = "aether_episode_outcomes_v656_v1"
REQUIRED_FIELDS = frozenset({
    "schema_version", "experiment_id", "dataset_role",
    "source_checkpoint_manifest_sha256", "environment_config_sha256",
    "depth", "reward_model", "source_world_id", "exploration", "replicate",
    "leaf_id", "policy_id", "policy_sha256", "evaluation_stream_id",
    "pairing_block_id", "evaluation_seed", "rng_bit_generator",
    "rng_library_version", "exogenous_draws_sha256", "episode_index",
    "terminal_arm_index", "terminal_reward",
})
_HASH_FIELDS = (
    "source_checkpoint_manifest_sha256", "environment_config_sha256",
    "policy_sha256", "exogenous_draws_sha256",
)


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_episode_record(record: Mapping[str, Any]) -> None:
    """Validate one policy × world × leaf × paired evaluation episode."""
    if not isinstance(record, Mapping):
        raise TypeError("episode record must be a mapping")
    missing = REQUIRED_FIELDS.difference(record)
    if missing:
        raise ValueError(f"episode record missing fields: {sorted(missing)}")
    if record["schema_version"] != SCHEMA_VERSION:
        raise ValueError("unsupported episode schema_version")
    for field in ("experiment_id", "reward_model", "source_world_id", "leaf_id",
                  "policy_id", "evaluation_stream_id", "pairing_block_id",
                  "rng_bit_generator", "rng_library_version"):
        if not isinstance(record[field], str) or not record[field].strip():
            raise ValueError(f"{field} must be a non-empty string")
    if record["dataset_role"] not in {"development", "confirmatory"}:
        raise ValueError("dataset_role must be development or confirmatory")
    for field in _HASH_FIELDS:
        value = record[field]
        if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value.lower()):
            raise ValueError(f"{field} must be a 64-character SHA-256 hex digest")
    for field in ("depth", "replicate", "evaluation_seed", "episode_index", "terminal_arm_index"):
        if not _is_int(record[field]) or record[field] < 0:
            raise ValueError(f"{field} must be a non-negative integer")
    if record["depth"] < 1:
        raise ValueError("depth must be positive")
    if record["terminal_arm_index"] >= 2 ** record["depth"]:
        raise ValueError("terminal_arm_index is outside the declared depth")
    for field in ("exploration", "terminal_reward"):
        value = record[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise ValueError(f"{field} must be finite numeric")
    if float(record["exploration"]) <= 0:
        raise ValueError("exploration must be positive")
    # IDs are provenance fields, not free-form labels: they must encode the
    # same source-world/leaf evaluation stream for all paired policies.
    expected_pair = f"{record['depth']}|{record['reward_model']}|{record['source_world_id']}|{record['leaf_id']}"
    expected_policy = f"{expected_pair}|{record['exploration']}|{record['replicate']}"
    if record["policy_id"] != expected_policy:
        raise ValueError("policy_id does not match condition/world/leaf/replicate")
    if record["pairing_block_id"] != expected_pair:
        raise ValueError("pairing_block_id does not match depth/model/world/leaf")
    if record["evaluation_stream_id"] != expected_pair:
        raise ValueError("evaluation_stream_id does not match pairing block")


def _record_id(record: Mapping[str, Any]) -> str:
    return "|".join(str(record[k]) for k in (
        "experiment_id", "depth", "reward_model", "source_world_id",
        "exploration", "replicate", "leaf_id", "episode_index",
    ))


def write_episode_records_jsonl_gz(
    records: Iterable[Mapping[str, Any]],
    output_path: str | Path,
    *,
    expected_records: int | None = None,
    expected_episodes_per_policy: int | None = None,
    expected_policies_per_pairing_block: int | None = None,
) -> dict[str, Any]:
    """Stream records to deterministic gzip JSONL and emit a SHA-256 manifest.

    SQLite provides bounded-memory duplicate and pairing checks. Output files
    are atomically replaced only after all validation checks pass.
    """
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest_path = output.with_suffix(output.suffix + ".manifest.json")
    if output.exists() or manifest_path.exists():
        raise FileExistsError("refusing to overwrite an existing raw-data artifact or manifest")
    output_tmp = None
    manifest_tmp = None
    db_tmp = None
    row_count = 0
    canonical_digest = hashlib.sha256()
    stream_meta = None
    db = None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent, prefix=output.name, suffix=".tmp", delete=False) as f:
            output_tmp = Path(f.name)
        with tempfile.NamedTemporaryFile(dir=output.parent, prefix="aether-index-", suffix=".sqlite", delete=False) as f:
            db_tmp = Path(f.name)
        db = sqlite3.connect(db_tmp)
        db.execute("CREATE TABLE records (record_id TEXT PRIMARY KEY)")
        db.execute("CREATE TABLE policies (policy_id TEXT PRIMARY KEY, pairing_block_id TEXT, n INTEGER, min_episode INTEGER, max_episode INTEGER)")
        db.execute("CREATE TABLE pairs (pairing_block_id TEXT, episode_index INTEGER, exogenous_hash TEXT, evaluation_seed INTEGER, rng_bit_generator TEXT, rng_library_version TEXT, PRIMARY KEY(pairing_block_id, episode_index))")
        with open(output_tmp, "wb") as raw:
            with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
                for record in records:
                    validate_episode_record(record)
                    current_meta = (record["experiment_id"], record["dataset_role"], record["source_checkpoint_manifest_sha256"])
                    if stream_meta is None:
                        stream_meta = current_meta
                    elif stream_meta != current_meta:
                        raise ValueError("one artifact cannot mix experiment, dataset role, or source checkpoint manifest")
                    rid = _record_id(record)
                    try:
                        db.execute("INSERT INTO records VALUES (?)", (rid,))
                    except sqlite3.IntegrityError as exc:
                        raise ValueError(f"duplicate episode record identity: {rid}") from exc
                    policy_id = record["policy_id"]
                    pair_id = record["pairing_block_id"]
                    ep = record["episode_index"]
                    existing = db.execute("SELECT pairing_block_id FROM policies WHERE policy_id=?", (policy_id,)).fetchone()
                    if existing is None:
                        db.execute("INSERT INTO policies VALUES (?, ?, 1, ?, ?)", (policy_id, pair_id, ep, ep))
                    else:
                        if existing[0] != pair_id:
                            raise ValueError("policy_id maps to more than one pairing block")
                        db.execute("UPDATE policies SET n=n+1, min_episode=min(min_episode, ?), max_episode=max(max_episode, ?) WHERE policy_id=?", (ep, ep, policy_id))
                    try:
                        db.execute("INSERT INTO pairs VALUES (?, ?, ?, ?, ?, ?)", (pair_id, ep, record["exogenous_draws_sha256"], record["evaluation_seed"], record["rng_bit_generator"], record["rng_library_version"]))
                    except sqlite3.IntegrityError:
                        prior = db.execute("SELECT exogenous_hash, evaluation_seed, rng_bit_generator, rng_library_version FROM pairs WHERE pairing_block_id=? AND episode_index=?", (pair_id, ep)).fetchone()
                        current = (record["exogenous_draws_sha256"], record["evaluation_seed"], record["rng_bit_generator"], record["rng_library_version"])
                        if tuple(prior) != current:
                            raise ValueError("paired policies have inconsistent exogenous stream provenance")
                    line = (json.dumps(dict(record), sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
                    gz.write(line)
                    canonical_digest.update(line)
                    row_count += 1
        db.commit()
        if row_count == 0:
            raise ValueError("episode record stream is empty")
        if expected_records is not None and row_count != expected_records:
            raise ValueError(f"expected {expected_records} records, found {row_count}")
        if expected_episodes_per_policy is not None:
            bad = db.execute("SELECT policy_id, n, min_episode, max_episode FROM policies WHERE n != ? OR min_episode != 0 OR max_episode != ? LIMIT 1", (expected_episodes_per_policy, expected_episodes_per_policy - 1)).fetchone()
            if bad:
                raise ValueError(f"policy episode coverage incomplete or unbalanced: {bad}")
        if expected_policies_per_pairing_block is not None:
            bad = db.execute("SELECT pairing_block_id, COUNT(*) FROM policies GROUP BY pairing_block_id HAVING COUNT(*) != ? LIMIT 1", (expected_policies_per_pairing_block,)).fetchone()
            if bad:
                raise ValueError(f"paired policy coverage mismatch: {bad}")
        db.close()
        compressed_hasher = hashlib.sha256()
        with output_tmp.open("rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                compressed_hasher.update(chunk)
        compressed_hash = compressed_hasher.hexdigest()
        manifest = {
            "schema_version": SCHEMA_VERSION,
            "file": output.name,
            "compression": "gzip",
            "format": "JSONL",
            "record_count": row_count,
            "compressed_sha256": compressed_hash,
            "canonical_jsonl_sha256": canonical_digest.hexdigest(),
            "record_identity": ["experiment_id", "depth", "reward_model", "source_world_id", "exploration", "replicate", "leaf_id", "episode_index"],
            "expected_episodes_per_policy": expected_episodes_per_policy,
            "expected_policies_per_pairing_block": expected_policies_per_pairing_block,
        }
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent, prefix=manifest_path.name, suffix=".tmp", delete=False) as f:
            manifest_tmp = Path(f.name)
            json.dump(manifest, f, indent=2, sort_keys=True)
            f.write("\n")
        os.replace(output_tmp, output)
        os.replace(manifest_tmp, manifest_path)
        return manifest
    except Exception:
        for path in (output_tmp, manifest_tmp):
            if path and path.exists():
                path.unlink()
        raise
    finally:
        if db is not None:
            db.close()
        if db_tmp and db_tmp.exists():
            db_tmp.unlink()


def evaluate_fixed_first_action_with_episode_records(
    env: Any,
    start_prefix: str,
    first_action: str,
    continuation_policy: Mapping[str, str],
    transition_uniforms: Any,
    reward_standard_normals: Any,
) -> dict[str, Any]:
    """Versioned evaluation primitive that returns each terminal reward.

    This mirrors the v6.49 evaluator's transition/reward semantics while
    preserving per-episode outcomes for an explicitly approved future run.
    It is not called by any historical or confirmatory experiment here.
    """
    depth = int(env.config.depth)
    p = float(env.config.correct_transition_probability)
    if not isinstance(start_prefix, str) or any(c not in "01" for c in start_prefix):
        raise ValueError("start_prefix must be a binary path prefix")
    if len(start_prefix) >= depth:
        raise ValueError("start_prefix must be an internal state")
    if first_action not in ("LEFT", "RIGHT"):
        raise ValueError("first_action must be LEFT or RIGHT")
    if not isinstance(continuation_policy, Mapping):
        raise TypeError("continuation_policy must be a mapping")
    u = np.asarray(transition_uniforms, dtype=float)
    z = np.asarray(reward_standard_normals, dtype=float)
    remaining = depth - len(start_prefix)
    if u.ndim != 2 or u.shape[1] != remaining or u.shape[0] < 2:
        raise ValueError("transition_uniforms must have shape (episodes>=2, remaining_depth)")
    if z.shape != (u.shape[0],):
        raise ValueError("reward_standard_normals must have shape (episodes,)")
    if not np.all(np.isfinite(u)) or np.any(u < 0.0) or np.any(u >= 1.0):
        raise ValueError("transition_uniforms must be finite values in [0, 1)")
    if not np.all(np.isfinite(z)):
        raise ValueError("reward_standard_normals must be finite")
    rewards = np.empty(u.shape[0], dtype=float)
    terminal_arms = np.empty(u.shape[0], dtype=int)
    requested_first = "0" if first_action == "LEFT" else "1"
    for episode in range(u.shape[0]):
        state = start_prefix
        for step in range(remaining):
            if step == 0:
                action = first_action
            else:
                action = continuation_policy.get(state)
                if action not in ("LEFT", "RIGHT"):
                    raise ValueError(f"continuation policy missing valid action at {state!r}")
            requested = requested_first if step == 0 else ("0" if action == "LEFT" else "1")
            other = "1" if requested == "0" else "0"
            state += requested if u[episode, step] < p else other
        arm = int(state, 2)
        terminal_arms[episode] = arm
        rewards[episode] = float(env.arm_means[arm]) + float(env.observation_noise_sd) * z[episode]
    return {
        "episodes": int(u.shape[0]),
        "mean_reward": float(np.mean(rewards)),
        "standard_error": float(np.std(rewards, ddof=1) / np.sqrt(len(rewards))),
        "sample_variance": float(np.var(rewards, ddof=1)),
        "terminal_arm_indices": terminal_arms.tolist(),
        "episode_rewards": rewards.tolist(),
    }
