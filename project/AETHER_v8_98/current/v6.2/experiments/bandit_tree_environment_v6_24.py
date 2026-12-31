"""Reproducible environment-only smoke diagnostic; no policy comparison."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree

seed = 20261202
out = {"version": "v6.25", "purpose": "environment implementation smoke diagnostic; not a benchmark result",
       "source": "Sezener & Dayan, UAI 2020, Section 6.1 and Appendix D", "seed": seed}
for label, cfg in [
    ("correlated", BanditTreeConfig(depth=7, reward_model="correlated_gaussian")),
    ("uncorrelated", BanditTreeConfig(depth=7, reward_model="uncorrelated_uniform")),
]:
    env = sample_bandit_tree(cfg, seed)
    q = env.exact_action_values()
    row = {"depth": cfg.depth, "arms": env.n_arms,
           "transition_requested_probability": cfg.correct_transition_probability,
           "latent_mean_min": float(env.arm_means.min()),
           "latent_mean_max": float(env.arm_means.max()),
           "latent_mean_average": float(env.arm_means.mean()),
           "observation_noise_variance": env.observation_noise_variance,
           "observation_noise_sd": env.observation_noise_sd,
           "root_action_values": q,
           "optimal_root_action": env.exact_optimal_root_action(),
           "objective_regret_if_other_action": env.objective_simple_regret(
               "RIGHT" if env.exact_optimal_root_action() == "LEFT" else "LEFT")}
    if label == "correlated":
        row.update({"mean_parameter": cfg.correlated_mean,
                    "kernel": "unit-amplitude RBF on binary path vectors, exp(-squared_distance/(2*ell^2)), ell=1",
                    "kernel_coordinate_convention": "implementation operationalization; not fully specified in paper appendix"})
    else:
        row.update({"latent_mean_support": [cfg.uncorrelated_low, cfg.uncorrelated_high]})
    out[label] = row

path = Path(__file__).resolve().parents[1] / "results" / "dev" / "bandit_tree_environment_v6_25_noise_variance_correction.json"
path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
print(json.dumps(out, indent=2))
