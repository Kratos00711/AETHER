"""Same-latent-world frozen-policy diagnostic with disjoint train/eval streams (v6.30)."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
from aether_v6.frozen_policy import (train_frozen_policy_from_arm_observations,
    evaluate_frozen_policy, exact_optimal_actions)
from aether_v6.uct_rollout_sampler import UCTLeafRolloutSampler


def cfg(depth, model):
    if model == "correlated_gaussian":
        return BanditTreeConfig(depth=depth, reward_model=model,
            correlated_observation_noise_variance=0.1, rbf_length_scale=1.0)
    return BanditTreeConfig(depth=depth, reward_model=model,
        uncorrelated_low=0.45, uncorrelated_high=0.55,
        uncorrelated_observation_noise_variance=0.01)


def main():
    worlds, policy_reps, obs_per_arm, samples = 12, 4, 64, 1024
    rows, summaries = [], []
    for depth in (3, 4):
      for mi, model in enumerate(("correlated_gaussian", "uncorrelated_uniform")):
        c = cfg(depth, model)
        for wi in range(worlds):
          world_seed = 730000 + depth*100000 + mi*10000 + wi
          env = sample_bandit_tree(c, world_seed)
          truth = env.leaf_state_action_values(1)
          oracle_policy = exact_optimal_actions(env)
          for pr in range(policy_reps):
            train_seed = 740000 + depth*100000 + mi*10000 + wi*100 + pr
            policy, estimates = train_frozen_policy_from_arm_observations(env, obs_per_arm, train_seed)
            for prefix in ("0", "1"):
              for action in ("LEFT", "RIGHT"):
                key = (prefix, action)
                offset = (action == "RIGHT") + int(prefix, 2)*10
                eval_seed = 750000 + depth*100000 + mi*10000 + wi*100 + pr*10 + offset
                frozen_clean = evaluate_frozen_policy(env, key, policy, samples, eval_seed, False)
                frozen_noisy = evaluate_frozen_policy(env, key, policy, samples, eval_seed+1000000, True)
                oracle_clean = evaluate_frozen_policy(env, key, oracle_policy, samples, eval_seed+2000000, False)
                uct = UCTLeafRolloutSampler(env, 1, exploration=0.5, seed=eval_seed+3000000)
                adaptive = uct.sample_many(key, samples)
                rows.append({"depth":depth,"reward_model":model,"world":wi,
                  "policy_replicate":pr,"world_seed":world_seed,"training_seed":train_seed,
                  "evaluation_seed":eval_seed,"leaf_key":[prefix,action],
                  "observations_per_arm":obs_per_arm,"q_star":float(truth[key]),
                  "frozen_noise_free_mean":float(frozen_clean.mean()),
                  "frozen_noise_free_bias":float(frozen_clean.mean()-truth[key]),
                  "frozen_noisy_mean":float(frozen_noisy.mean()),
                  "frozen_noisy_variance":float(frozen_noisy.var(ddof=1)),
                  "oracle_noise_free_bias":float(oracle_clean.mean()-truth[key]),
                  "adaptive_uct_mean":float(adaptive.mean()),
                  "adaptive_uct_bias":float(adaptive.mean()-truth[key]),
                  "adaptive_uct_variance":float(adaptive.var(ddof=1)),
                  "uct_tree_simulations":uct.total_tree_simulations,
                  "training_estimate_rmse":float(np.sqrt(np.mean((estimates-env.arm_means)**2)))})
        for method, field in (("same_world_frozen","frozen_noise_free_bias"),
                              ("adaptive_uct","adaptive_uct_bias"),
                              ("privileged_oracle","oracle_noise_free_bias")):
          subset=[r for r in rows if r["depth"]==depth and r["reward_model"]==model]
          vals=np.asarray([r[field] for r in subset],dtype=float)
          summaries.append({"depth":depth,"reward_model":model,"method":method,
            "candidate_rows":len(subset),"mean_absolute_bias":float(np.mean(np.abs(vals))),
            "mean_signed_bias":float(np.mean(vals)),"bias_sd":float(np.std(vals,ddof=1)),
            "evaluation_worlds":worlds,"policy_replicates_per_world":policy_reps})
    out={"experiment":"same_world_frozen_policy_v6_30",
      "classification":"development diagnostic; not confirmatory",
      "design":{"depths":[3,4],"models":["correlated_gaussian","uncorrelated_uniform"],
        "evaluation_worlds":worlds,"policy_replicates_per_world":policy_reps,
        "observations_per_arm_training":obs_per_arm,"samples_per_candidate_method":samples,
        "training":"64 noisy observations per arm from the same latent evaluation world, using an independent training RNG stream; policy frozen before evaluation",
        "evaluation":"disjoint RNG streams for frozen, oracle and adaptive UCT methods",
        "information_privilege":"training directly samples every arm; diagnostic upper-information regime, not deployable active-learning policy",
        "oracle":"uses true evaluation-world arm means; privileged diagnostic reference only",
        "adaptive_uct_exploration":0.5,"pst_height":1},
      "summary":summaries,"rows":rows}
    target=Path(__file__).resolve().parents[1]/"results"/"dev"/"same_world_frozen_policy_v6_30.json"
    target.write_text(json.dumps(out,indent=2)+"\n")
    for s in summaries: print(s)

if __name__=="__main__": main()
