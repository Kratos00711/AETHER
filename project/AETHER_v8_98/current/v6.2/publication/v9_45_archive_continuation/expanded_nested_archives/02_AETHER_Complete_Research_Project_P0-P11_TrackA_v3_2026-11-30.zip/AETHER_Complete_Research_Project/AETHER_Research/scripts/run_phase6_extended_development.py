"""Expanded P6 development-only sensitivity: probe reuse and B8 budget/rollout grid."""
from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

import numpy as np
import scipy.stats as st
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aether.envs.t1_repeated_game import T1Config
from aether.oracles.t1_dp import T1ExactDP
from aether.estimators.uncertainty import posterior_mean_action_values
from triage.planners import bamcp_action, probe_decision


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def paired_ci(x: np.ndarray, seed: int, n_boot: int) -> list[float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(n_boot, len(x)))
    m = x[idx].mean(axis=1)
    return [float(np.quantile(m, .025)), float(np.quantile(m, .975))]


def episode(policy: str, cfg: T1Config, theta: np.ndarray, uniforms: np.ndarray,
            seed: int, *, scale: float = 1.0, probe_models: int = 256,
            bamcp: dict | None = None) -> tuple[float, int]:
    counts = (0,) * 9
    total = 0.0
    probes = 0
    dp = T1ExactDP(cfg) if policy == "exact_dp" else None
    for t in range(cfg.horizon):
        remaining = cfg.horizon - t
        if policy == "exact_dp":
            action = dp.best_action(counts, remaining)
        elif policy == "posterior_mean":
            action = int(np.argmax(posterior_mean_action_values(cfg, counts)))
        elif policy == "probe":
            decision = probe_decision(
                cfg, counts, remaining_decisions=max(0, remaining - 1),
                context_frequencies=(1/3, 1/3, 1/3), h_eff_scale=scale,
                n_models=probe_models, seed=seed + 7919 * (t + 1),
            )
            action = decision.action
            probes += int(decision.route == "PROBE")
        elif policy == "bamcp":
            opts = dict(bamcp or {})
            decision = bamcp_action(
                cfg, counts, remaining_decisions=remaining,
                seed=seed + 104729 * (t + 1), **opts,
            )
            action = decision.action
        else:
            raise ValueError(policy)
        response = min(int(np.searchsorted(np.cumsum(theta[action]), uniforms[t], side="right")), 2)
        total += float(cfg.payoff[action][response])
        nxt = list(counts)
        nxt[action * 3 + response] += 1
        counts = tuple(nxt)
    return total, probes


def main() -> None:
    cfg_path = ROOT / "configs/phase6/extended_development.yaml"
    cfg_data = yaml.safe_load(cfg_path.read_text())
    cfg = T1Config(horizon=int(cfg_data["horizon"]), prior=tuple(cfg_data["prior"]))
    n = int(cfg_data["n_seeds"])
    root = np.random.SeedSequence(int(cfg_data["seed_base"]))
    inputs = []
    manifest = []
    for i, child in enumerate(root.spawn(n)):
        model_ss, env_ss, policy_ss = child.spawn(3)
        model_rng = np.random.default_rng(model_ss)
        env_rng = np.random.default_rng(env_ss)
        theta = np.stack([model_rng.dirichlet(cfg.prior) for _ in range(3)])
        uniforms = env_rng.random(cfg.horizon)
        policy_seed = int(np.random.default_rng(policy_ss).integers(0, 2**31-1))
        inputs.append((theta, uniforms, policy_seed))
        manifest.append({"episode": i, "spawn_key": list(child.spawn_key),
                         "model_spawn_key": list(model_ss.spawn_key),
                         "environment_spawn_key": list(env_ss.spawn_key),
                         "policy_spawn_key": list(policy_ss.spawn_key),
                         "policy_seed": policy_seed})

    exact = np.asarray([episode("exact_dp", cfg, th, u, sd)[0] for th, u, sd in inputs])
    output = {
        "run_id": "AETHER-P6-EXT-DEV-2026-11-28-001",
        "phase": "P6", "seed_role": "development_only", "n_seeds": n,
        "horizon": cfg.horizon, "exact_dp_mean_return": float(exact.mean()),
        "exact_dp_prior_value": float(T1ExactDP(cfg).solve().value),
        "policies": {}, "probe_sensitivity": {}, "bamcp_grid": {},
        "interpretation": "Development-only sensitivity evidence; not confirmatory and not used to tune on test seeds.",
    }
    for policy in ("posterior_mean",):
        vals = np.asarray([episode(policy, cfg, th, u, sd)[0] for th, u, sd in inputs])
        reg = exact - vals
        output["policies"][policy] = {
            "mean_return": float(vals.mean()), "mean_paired_regret": float(reg.mean()),
            "paired_regret_95_ci": paired_ci(reg, int(cfg_data["seed_base"])+11,
                                                int(cfg_data["bootstrap_replicates"])),
        }

    for j, scale in enumerate(cfg_data["probe_h_eff_scales"]):
        vals, probe_counts = [], []
        for th, u, sd in inputs:
            ret, count = episode("probe", cfg, th, u, sd, scale=float(scale),
                                 probe_models=int(cfg_data["probe_posterior_models"]))
            vals.append(ret); probe_counts.append(count)
        vals = np.asarray(vals); reg = exact - vals
        output["probe_sensitivity"][str(scale)] = {
            "mean_return": float(vals.mean()), "mean_paired_regret": float(reg.mean()),
            "paired_regret_95_ci": paired_ci(reg, int(cfg_data["seed_base"])+100+j,
                                                int(cfg_data["bootstrap_replicates"])),
            "mean_probes_per_episode": float(np.mean(probe_counts)),
            "probe_rate_per_decision": float(np.sum(probe_counts)/(n*cfg.horizon)),
        }

    for j, spec in enumerate(cfg_data["bamcp_grid"]):
        vals = np.asarray([
            episode("bamcp", cfg, th, u, sd,
                    bamcp={"simulations": int(spec["simulations"]),
                           "rollout_policy": spec["rollout_policy"],
                           "rollout_epsilon": float(spec["rollout_epsilon"]),
                           "root_recommendation": spec["root_recommendation"]})[0]
            for th, u, sd in inputs
        ])
        reg = exact - vals
        key = f"{spec['simulations']}_{spec['rollout_policy']}_root-{spec['root_recommendation']}"
        output["bamcp_grid"][key] = {
            "spec": spec, "mean_return": float(vals.mean()),
            "mean_paired_regret": float(reg.mean()),
            "paired_regret_95_ci": paired_ci(reg, int(cfg_data["seed_base"])+300+j,
                                                int(cfg_data["bootstrap_replicates"])),
        }

    seed_path = ROOT / "results/phase6/P6_EXTENDED_DEV_SEED_MANIFEST.json"
    seed_path.write_text(json.dumps({"seed_role": "development_only", "seed_base": cfg_data["seed_base"],
                                     "n_seeds": n, "seed_tree": "SeedSequence.spawn: episode -> model/environment/policy",
                                     "episodes": manifest}, indent=2)+"\n")
    source_paths = [cfg_path, ROOT/"scripts/run_phase6_extended_development.py",
                    ROOT/"src/triage/planners/probe.py", ROOT/"src/triage/planners/arena_probe.py",
                    ROOT/"src/triage/planners/bamcp.py", ROOT/"src/triage/planners/allocator.py",
                    ROOT/"src/triage/models/dirichlet_model.py", ROOT/"src/triage/envs/arena_n.py",
                    ROOT/"src/aether/envs/t1_repeated_game.py", ROOT/"src/aether/oracles/t1_dp.py"]
    output["configuration_path"] = str(cfg_path.relative_to(ROOT))
    output["configuration_sha256"] = sha(cfg_path)
    output["seed_manifest_path"] = str(seed_path.relative_to(ROOT))
    output["seed_manifest_sha256"] = sha(seed_path)
    output["source_sha256"] = {str(p.relative_to(ROOT)): sha(p) for p in source_paths}
    output["source_sha256_at_run"] = dict(output["source_sha256"])
    current_paths = sorted(set([str(p.relative_to(ROOT)) for p in source_paths] +
                                ["src/triage/planners/__init__.py", "pyproject.toml"]))
    output["source_sha256_current"] = {rel: sha(ROOT / rel) for rel in current_paths}
    output["source_hash_note"] = "source_sha256_at_run records the experiment source snapshot; source_sha256_current records the synchronized release source."
    output["commit_hash"] = None
    output["provenance_note"] = "No Git metadata in release; source/config/seed hashes recorded."
    out_path = ROOT / "results/phase6/P6_EXTENDED_DEV_RESULTS.json"
    out_path.write_text(json.dumps(output, indent=2)+"\n")
    print(json.dumps({"results": str(out_path), "seeds": n,
                      "probe": output["probe_sensitivity"], "bamcp": output["bamcp_grid"]}, indent=2))


if __name__ == "__main__":
    main()
