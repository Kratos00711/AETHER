"""Controlled rollout-error decomposition for AETHER v6.28 (development only)."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
from aether_v6.rollout_decomposition import decompose_leaf_rollout
from aether_v6.uct_rollout_sampler import UCTLeafRolloutSampler


def config(depth, model):
    if model == "correlated_gaussian":
        return BanditTreeConfig(depth=depth, reward_model=model,
            correlated_observation_noise_variance=0.1, rbf_length_scale=1.0)
    return BanditTreeConfig(depth=depth, reward_model=model,
        uncorrelated_low=0.45, uncorrelated_high=0.55,
        uncorrelated_observation_noise_variance=0.01)


def main():
    samples = 4096
    rows = []
    for depth in (3, 4):
        for model in ("correlated_gaussian", "uncorrelated_uniform"):
            for env_rep in range(4):
                env_seed = 828000 + depth*1000 + (0 if model == "correlated_gaussian" else 100) + env_rep
                env = sample_bandit_tree(config(depth, model), env_seed)
                # Every PST frontier state-action is represented, not a cherry-picked leaf.
                pst_height = 1
                for i in range(2 ** pst_height):
                    prefix = format(i, f"0{pst_height}b")
                    for action in ("LEFT", "RIGHT"):
                        key = (prefix, action)
                        control = decompose_leaf_rollout(env, key, samples=samples,
                                                         seed=env_seed + 50000 + i*10 + (action == "RIGHT"))
                        sampler = UCTLeafRolloutSampler(env, pst_height, exploration=0.5,
                            seed=env_seed + 90000 + i*10 + (action == "RIGHT"))
                        adaptive = sampler.sample_many(key, samples)
                        rows.append({
                            "depth": depth, "reward_model": model,
                            "environment_replicate": env_rep, "environment_seed": env_seed,
                            "leaf_key": list(key), "samples": samples,
                            "q_star": control.q_star,
                            "successor_values": list(control.successor_values),
                            "successor_probabilities": list(control.successor_probabilities),
                            "first_transition_value_variance": control.transition_variance,
                            "terminal_observation_noise_variance": control.terminal_noise_variance,
                            "oracle_policy_noise_free_mean": control.oracle_mean_noise_free,
                            "oracle_policy_noisy_mean": control.oracle_mean_noisy,
                            "oracle_policy_noise_free_variance": control.oracle_noise_free_variance,
                            "oracle_policy_noisy_variance": control.oracle_noisy_variance,
                            "oracle_policy_mc_gap": control.oracle_policy_gap,
                            "adaptive_uct_mean": float(adaptive.mean()),
                            "adaptive_uct_variance": float(adaptive.var(ddof=1)),
                            "adaptive_uct_bias_vs_q_star": float(adaptive.mean()-control.q_star),
                            "adaptive_uct_tree_simulations": sampler.total_tree_simulations,
                        })
    out = {
        "experiment": "uct_rollout_error_decomposition_v6_28",
        "classification": "development diagnostic; not confirmatory or paper-scale",
        "design": {"depths": [3,4], "models": ["correlated_gaussian", "uncorrelated_uniform"],
                   "environment_replicates_per_condition": 4, "pst_height": 1,
                   "all_frontier_state_actions": True, "samples_per_control": samples,
                   "uct_exploration": 0.5,
                   "oracle_policy_warning": "Oracle policy uses evaluation-world latent arm means; privileged diagnostic only, not a fair learned-policy baseline."},
        "rows": rows,
    }
    target = Path(__file__).resolve().parents[1] / "results" / "dev" / "uct_rollout_error_decomposition_v6_28.json"
    target.write_text(json.dumps(out, indent=2) + "\n")
    for depth in (3,4):
        for model in ("correlated_gaussian", "uncorrelated_uniform"):
            subset = [r for r in rows if r['depth']==depth and r['reward_model']==model]
            print(depth, model, "mean_abs_uct_bias", float(np.mean([abs(r['adaptive_uct_bias_vs_q_star']) for r in subset])),
                  "mean_abs_oracle_mc_gap", float(np.mean([abs(r['oracle_policy_mc_gap']) for r in subset])),
                  "mean_transition_var", float(np.mean([r['first_transition_value_variance'] for r in subset])),
                  "mean_uct_var", float(np.mean([r['adaptive_uct_variance'] for r in subset])))

if __name__ == '__main__':
    main()
