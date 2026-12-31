"""AETHER v6.44: resumable, atomic UCT replication units.

One unit = one (depth, reward model, world index, exploration coefficient),
containing eight independent search replicates over four candidate leaves.
Each completed unit is written atomically and validated before reuse.
This script deliberately does not aggregate or infer from incomplete strata.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import tempfile
import time
from pathlib import Path
from typing import Any

import numpy as np
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
from aether_v6.uct_rollout_sampler import UCTLeafRolloutSampler
from aether_v6.uct_policy_extraction import extract_uct_policy
from aether_v6.budgeted_frozen_policy import exact_frozen_policy_value

ROOT = Path(__file__).resolve().parents[1]
GRID = (0.5, float(np.sqrt(2.0)), 2.0)
MODELS = ("correlated_gaussian", "uncorrelated_uniform")
DEPTHS = (3, 4)
WORLDS_PER_STRATUM = 96
REPLICATES = 8
FALLBACK = "left"
EXPERIMENT = "uct_checkpointed_replication_v6_44"
CHECKPOINT_ROOT = ROOT / "results/dev/uct_v6_44_checkpoints"
MANIFEST = CHECKPOINT_ROOT / "manifest.json"


def cfg(depth: int, model: str) -> BanditTreeConfig:
    if model == "correlated_gaussian":
        return BanditTreeConfig(depth=depth, reward_model=model,
                                correlated_observation_noise_variance=0.1,
                                rbf_length_scale=1.0)
    if model == "uncorrelated_uniform":
        return BanditTreeConfig(depth=depth, reward_model=model,
                                uncorrelated_low=0.45, uncorrelated_high=0.55,
                                uncorrelated_observation_noise_variance=0.01)
    raise ValueError(f"Unknown reward model: {model}")


def candidate_keys():
    return [(p, a) for p in ("0", "1") for a in ("LEFT", "RIGHT")]


def world_seed(depth: int, model_index: int, world_index: int) -> int:
    # New v6.44 seed family; intentionally disjoint from v6.37/v6.40 seeds.
    return 144_400_000 + depth * 100_000 + model_index * 10_000 + world_index


def search_seed(depth: int, model_index: int, world_index: int,
                coefficient_index: int, leaf_index: int, replicate: int) -> int:
    return (1_444_000_000 + depth * 10_000_000 + model_index * 1_000_000
            + world_index * 10_000 + coefficient_index * 1_000
            + leaf_index * 100 + replicate)


def unit_id(depth: int, model: str, world_index: int, coefficient_index: int) -> str:
    return f"d{depth}_{model}_w{world_index:03d}_c{coefficient_index}"


def config_record() -> dict[str, Any]:
    return {
        "experiment": EXPERIMENT,
        "depths": list(DEPTHS), "reward_models": list(MODELS),
        "worlds_per_depth_reward_stratum": WORLDS_PER_STRATUM,
        "exploration_grid_frozen": list(GRID),
        "replicates_per_world_coefficient": REPLICATES,
        "candidate_state_actions_per_run": 4,
        "rollout_budget_per_candidate": {"depth_3": 4 * 2**3, "depth_4": 4 * 2**4},
        "fallback": FALLBACK,
        "seed_family": "v6.44 independent deterministic seed namespace; no v6.37-v6.40 seed reuse",
        "checkpoint_unit": "one depth x reward_model x world_index x exploration_index; 8 replicates x 4 candidate leaves",
        "classification": "development replication; not confirmatory; no tuning",
    }


def canonical_hash(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, sort_keys=True)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise


def initialize_manifest(root: Path = CHECKPOINT_ROOT) -> dict[str, Any]:
    path = root / "manifest.json"
    config = config_record()
    if path.exists():
        existing = json.loads(path.read_text())
        if existing.get("config_sha256") != canonical_hash(config):
            raise ValueError("Checkpoint manifest configuration mismatch; refusing to mix runs")
        return existing
    manifest = {
        "experiment": EXPERIMENT,
        "config": config,
        "config_sha256": canonical_hash(config),
        "completed_units": {},
        "status": "in_progress",
        "expected_units": len(DEPTHS) * len(MODELS) * WORLDS_PER_STRATUM * len(GRID),
    }
    atomic_write_json(path, manifest)
    return manifest


def verify_unit(path: Path, expected_config_hash: str | None = None) -> dict[str, Any]:
    data = json.loads(path.read_text())
    if data.get("experiment") != EXPERIMENT:
        raise ValueError("Wrong experiment checkpoint")
    if expected_config_hash and data.get("config_sha256") != expected_config_hash:
        raise ValueError("Checkpoint config hash mismatch")
    candidate = data.get("candidate_records", [])
    policies = data.get("policy_map_records", [])
    if len(candidate) != REPLICATES * 4 or len(policies) != REPLICATES * 4:
        raise ValueError("Incomplete checkpoint unit: expected 32 candidate and 32 policy records")
    keys = [(r["replicate"], tuple(r["leaf_key"])) for r in candidate]
    if len(set(keys)) != REPLICATES * 4:
        raise ValueError("Duplicate candidate records in checkpoint")
    pkeys = [(r["replicate"], tuple(r["leaf_key"])) for r in policies]
    if set(keys) != set(pkeys):
        raise ValueError("Candidate/policy record key mismatch")
    return data


def register_verified_checkpoint(path: Path, checkpoint_root: Path, payload: dict[str, Any]) -> None:
    """Idempotently register a verified atomic unit in the manifest.

    This repairs the crash window where the unit file was atomically committed
    but the manifest update had not yet completed.
    """
    manifest_path = checkpoint_root / "manifest.json"
    latest = json.loads(manifest_path.read_text())
    uid = payload["unit_id"]
    latest["completed_units"][uid] = {
        "path": str(path.relative_to(checkpoint_root)),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "candidate_records": len(payload["candidate_records"]),
        "policy_map_records": len(payload["policy_map_records"]),
        "elapsed_seconds": payload["elapsed_seconds"],
    }
    atomic_write_json(manifest_path, latest)


def run_unit(depth: int, model: str, world_index: int, coefficient_index: int,
             checkpoint_root: Path = CHECKPOINT_ROOT) -> dict[str, Any]:
    if depth not in DEPTHS or model not in MODELS:
        raise ValueError("Unsupported depth/reward-model stratum")
    if not 0 <= world_index < WORLDS_PER_STRATUM:
        raise ValueError("world_index outside preregistered development range")
    if not 0 <= coefficient_index < len(GRID):
        raise ValueError("coefficient_index outside frozen grid")

    manifest = initialize_manifest(checkpoint_root)
    config_hash = manifest["config_sha256"]
    uid = unit_id(depth, model, world_index, coefficient_index)
    output = checkpoint_root / f"depth_{depth}" / model / f"{uid}.json"
    if output.exists():
        existing = verify_unit(output, config_hash)
        # A prior interruption may have occurred after the unit file commit
        # but before manifest registration. Reconcile that crash window.
        current_manifest = json.loads((checkpoint_root / "manifest.json").read_text())
        if uid not in current_manifest["completed_units"]:
            register_verified_checkpoint(output, checkpoint_root, existing)
        return existing

    model_index = MODELS.index(model)
    exploration = GRID[coefficient_index]
    env = sample_bandit_tree(cfg(depth, model), world_seed(depth, model_index, world_index))
    qvals = env.leaf_state_action_values(1)
    budget = 4 * (2**depth)
    candidate_records, policy_records, run_records = [], [], []
    started = time.perf_counter()

    for replicate in range(REPLICATES):
        regrets = []
        for leaf_index, key in enumerate(candidate_keys()):
            seed = search_seed(depth, model_index, world_index, coefficient_index,
                               leaf_index, replicate)
            sampler = UCTLeafRolloutSampler(env, 1, exploration=exploration, seed=seed)
            t0 = time.perf_counter()
            observations = [sampler.sample(key) for _ in range(budget)]
            elapsed = time.perf_counter() - t0
            policy, diag = extract_uct_policy(sampler, key, fallback=FALLBACK, seed=seed + 19)
            policy_value = float(exact_frozen_policy_value(env, key, policy))
            regret = float(qvals[key] - policy_value)
            regrets.append(regret)
            policy_map = {str(s): str(a) for s, a in sorted(policy.items())}
            candidate_records.append({
                "depth": depth, "reward_model": model, "world_index": world_index,
                "replicate": replicate, "exploration": exploration,
                "leaf_key": list(key), "rollout_budget": budget,
                "tree_simulations": int(sampler.total_tree_simulations),
                "tree_nodes_total": int(sum(len(t.nodes) for t in sampler._trees.values())),
                "fallback_fraction": float(diag["fallback_fraction"]),
                "represented_states": int(diag["represented_states"]),
                "visited_states": int(diag["visited_states"]),
                "visited_state_fraction": float(diag["visited_states"] / max(1, diag["expected_reachable_states"])),
                "visited_state_keys": diag["visited_state_keys"],
                "state_visit_counts": diag["state_visit_counts"],
                "policy_regret": regret, "search_wall_seconds": float(elapsed),
                "terminal_first_transition_bypasses": int(sum(len(o.successor_state) == depth for o in observations)),
            })
            policy_records.append({
                "depth": depth, "reward_model": model, "world_index": world_index,
                "replicate": replicate, "exploration": exploration,
                "leaf_key": list(key), "policy": policy_map,
                "visited_state_keys": diag["visited_state_keys"],
                "state_visit_counts": diag["state_visit_counts"],
                "fallback_state_keys": sorted(set(policy_map) - set(diag["visited_state_keys"])),
            })
        run_records.append({
            "depth": depth, "reward_model": model, "world_index": world_index,
            "replicate": replicate, "exploration": exploration,
            "mean_four_candidate_regret": float(np.mean(regrets)),
        })

    payload = {
        "experiment": EXPERIMENT, "unit_id": uid,
        "config_sha256": config_hash,
        "unit_config": {"depth": depth, "reward_model": model, "world_index": world_index,
                         "coefficient_index": coefficient_index, "exploration": exploration,
                         "world_seed": world_seed(depth, model_index, world_index)},
        "candidate_records": candidate_records,
        "policy_map_records": policy_records,
        "run_level_records": run_records,
        "elapsed_seconds": float(time.perf_counter() - started),
        "completed": True,
    }
    atomic_write_json(output, payload)
    verified = verify_unit(output, config_hash)

    # Manifest update occurs only after atomic write and read-back validation.
    register_verified_checkpoint(output, checkpoint_root, verified)
    return verified


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--depth", type=int, required=True, choices=DEPTHS)
    parser.add_argument("--reward-model", required=True, choices=MODELS)
    parser.add_argument("--world-index", type=int, required=True)
    parser.add_argument("--coefficient-index", type=int, required=True, choices=range(len(GRID)))
    args = parser.parse_args()
    result = run_unit(args.depth, args.reward_model, args.world_index, args.coefficient_index)
    print(json.dumps({"unit_id": result["unit_id"], "candidate_records": len(result["candidate_records"]),
                      "policy_maps": len(result["policy_map_records"]),
                      "elapsed_seconds": result["elapsed_seconds"], "completed": result["completed"]}, indent=2))


if __name__ == "__main__":
    main()
