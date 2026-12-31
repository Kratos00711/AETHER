"""Disjoint-world frozen continuation-policy transfer diagnostic (v6.29)."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
from aether_v6.frozen_policy import (train_majority_frozen_policy, evaluate_frozen_policy)
from aether_v6.uct_rollout_sampler import UCTLeafRolloutSampler
from aether_v6.rollout_decomposition import decompose_leaf_rollout


def cfg(depth, model):
    if model == "correlated_gaussian":
        return BanditTreeConfig(depth=depth, reward_model=model,
            correlated_observation_noise_variance=0.1, rbf_length_scale=1.0)
    return BanditTreeConfig(depth=depth, reward_model=model,
        uncorrelated_low=0.45, uncorrelated_high=0.55,
        uncorrelated_observation_noise_variance=0.01)


def main():
    train_n, train_reps, eval_n, samples = 64, 1, 16, 2048
    rows, summaries = [], []
    for depth in (3, 4):
        for model_idx, model in enumerate(("correlated_gaussian", "uncorrelated_uniform")):
            c = cfg(depth, model)
            for train_rep in range(train_reps):
                train_base = 629000 + depth*100000 + model_idx*10000 + train_rep*1000
                train_worlds = [sample_bandit_tree(c, train_base + i) for i in range(train_n)]
                policy = train_majority_frozen_policy(train_worlds)
                # Training worlds are discarded before held-out evaluation begins.
                del train_worlds
                for rep in range(eval_n):
                    seed = 639000 + depth*10000 + model_idx*1000 + rep
                    env = sample_bandit_tree(c, seed)
                    truth = env.leaf_state_action_values(1)
                    oracle_actions = __import__('aether_v6.frozen_policy', fromlist=['exact_optimal_actions']).exact_optimal_actions(env)
                    oracle = {**policy}
                    for state, action in oracle_actions.items():
                        oracle[state] = action
                    for prefix in ("0", "1"):
                        for action in ("LEFT", "RIGHT"):
                            key = (prefix, action)
                            offset = (action == "RIGHT") + int(prefix, 2)*10
                            frozen = evaluate_frozen_policy(env, key, policy, samples, seed + 100000 + offset, True)
                            frozen_clean = evaluate_frozen_policy(env, key, policy, samples, seed + 110000 + offset, False)
                            oracle_clean = evaluate_frozen_policy(env, key, oracle, samples, seed + 120000 + offset, False)
                            sampler = UCTLeafRolloutSampler(env, 1, exploration=0.5, seed=seed + 130000 + offset)
                            adaptive = sampler.sample_many(key, samples)
                            row = {
                            "depth": depth, "reward_model": model, "training_replicate": train_rep, "evaluation_replicate": rep,
                            "evaluation_seed": seed, "leaf_key": [prefix, action],
                            "samples_per_method": samples, "q_star": float(truth[key]),
                            "frozen_policy_mean_noisy": float(frozen.mean()),
                            "frozen_policy_mean_noise_free": float(frozen_clean.mean()),
                            "frozen_policy_variance_noisy": float(frozen.var(ddof=1)),
                            "frozen_policy_bias_noise_free": float(frozen_clean.mean()-truth[key]),
                            "oracle_policy_mean_noise_free": float(oracle_clean.mean()),
                            "oracle_policy_bias_noise_free": float(oracle_clean.mean()-truth[key]),
                            "adaptive_uct_mean": float(adaptive.mean()),
                            "adaptive_uct_variance": float(adaptive.var(ddof=1)),
                            "adaptive_uct_bias": float(adaptive.mean()-truth[key]),
                            "adaptive_tree_simulations": sampler.total_tree_simulations,
                        }
                            rows.append(row)
            for method, field in (("frozen", "frozen_policy_bias_noise_free"),
                                  ("adaptive_uct", "adaptive_uct_bias"),
                                  ("oracle_privileged", "oracle_policy_bias_noise_free")):
                subset = [r for r in rows if r["depth"] == depth and r["reward_model"] == model]
                summaries.append({"depth": depth, "reward_model": model, "method": method,
                    "mean_absolute_bias": float(np.mean([abs(r[field]) for r in subset])),
                    "mean_signed_bias": float(np.mean([r[field] for r in subset])),
                    "evaluation_worlds": eval_n, "candidate_rows": len(subset)})
    out = {
        "experiment": "frozen_policy_transfer_v6_29",
        "classification": "development diagnostic; not confirmatory",
        "design": {"depths": [3,4], "models": ["correlated_gaussian", "uncorrelated_uniform"],
            "training_worlds_per_policy": train_n, "independent_training_policy_replicates": train_reps, "heldout_evaluation_worlds_per_policy": eval_n,
            "pst_height": 1, "all_frontier_state_actions": True, "samples_per_method": samples,
            "frozen_policy": "state-wise majority of exact optimal-action labels from disjoint training worlds",
            "label_privilege": "training labels use latent training-world arm means; no evaluation-world leakage, but this is a privileged supervised transfer diagnostic, not a deployable learned policy",
            "oracle_privilege": "evaluation-world exact optimal policy; diagnostic upper reference only",
            "adaptive_uct_exploration": 0.5},
        "summary": summaries, "rows": rows}
    target = Path(__file__).resolve().parents[1] / "results" / "dev" / "frozen_policy_transfer_v6_29.json"
    target.write_text(json.dumps(out, indent=2) + "\n")
    for x in summaries: print(x)

if __name__ == "__main__": main()
