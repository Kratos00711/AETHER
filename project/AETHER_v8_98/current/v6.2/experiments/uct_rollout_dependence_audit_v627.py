"""Dependence/drift audit for persistent UCT rollout observations.

Development diagnostic only. Fixed latent environment per condition; independent
UCT/sampler seeds provide replicate sequences. Not a paper-scale reproduction.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
from aether_v6.uct_rollout_sampler import UCTLeafRolloutSampler
from aether_v6.rollout_diagnostics import diagnose_rollout_sequence


def _condition(depth: int, model: str):
    if model == "correlated_gaussian":
        return BanditTreeConfig(depth=depth, reward_model=model,
                                correlated_observation_noise_variance=0.1,
                                rbf_length_scale=1.0)
    return BanditTreeConfig(depth=depth, reward_model=model,
                            uncorrelated_low=0.45, uncorrelated_high=0.55,
                            uncorrelated_observation_noise_variance=0.01)


def main():
    depths = (3, 4, 5)
    models = ("correlated_gaussian", "uncorrelated_uniform")
    replicates, samples, batches = 8, 2048, 8
    rows = []
    for di, depth in enumerate(depths):
        for mi, model in enumerate(models):
            env_seed = 62000 + 100 * di + mi
            env = sample_bandit_tree(_condition(depth, model), env_seed)
            pst_height = 1
            key = ("0", "LEFT")
            truth = float(env.leaf_state_action_values(pst_height)[key])
            replicate_rows = []
            for rep in range(replicates):
                sampler = UCTLeafRolloutSampler(
                    env, pst_height=pst_height, exploration=0.5,
                    seed=73000 + 1000 * di + 100 * mi + rep)
                values = sampler.sample_many(key, samples)
                d = diagnose_rollout_sequence(values, batches=batches, max_lag=80)
                lo, hi = d.confidence_interval_95
                replicate_rows.append({
                    "replicate": rep,
                    "sample_mean": d.mean,
                    "sample_variance": d.variance,
                    "sample_skewness": d.skewness,
                    "sample_excess_kurtosis": d.excess_kurtosis,
                    "bias_vs_exact_q": d.mean - truth,
                    "naive_iid_se": d.naive_iid_standard_error,
                    "batch_means_se": d.batch_means_standard_error,
                    "ess": d.effective_sample_size,
                    "ess_fraction": d.effective_sample_size / samples,
                    "lag1_autocorrelation": d.lag1_autocorrelation,
                    "max_abs_autocorrelation_lag1_80": d.max_abs_autocorrelation,
                    "first_last_batch_drift_sd": d.first_last_drift,
                    "absolute_first_last_batch_drift_sd": abs(d.first_last_drift),
                    "linear_trend_per_sample": d.linear_trend_per_sample,
                    "first_batch_mean": d.first_batch_mean,
                    "last_batch_mean": d.last_batch_mean,
                    "batch_means": list(d.batch_means),
                    "naive_iid_interval_hit_descriptive": bool(
                        d.mean - 1.96 * d.naive_iid_standard_error <= truth <=
                        d.mean + 1.96 * d.naive_iid_standard_error),
                    "batch_means_interval_hit_descriptive": bool(lo <= truth <= hi),
                    "uct_tree_count": sampler.tree_count,
                    "uct_simulations": sampler.total_tree_simulations,
                })
            means = np.asarray([r["sample_mean"] for r in replicate_rows])
            batch_se = np.asarray([r["batch_means_se"] for r in replicate_rows])
            rows.append({
                "depth": depth,
                "n_arms": 2 ** depth,
                "reward_model": model,
                "environment_seed": env_seed,
                "leaf_state_action": list(key),
                "exact_q_star": truth,
                "replicates": replicate_rows,
                "summary": {
                    "replicates": replicates,
                    "samples_per_replicate": samples,
                    "mean_abs_bias": float(np.mean(np.abs(means - truth))),
                    "pooled_mean": float(means.mean()),
                    "between_replicate_se": float(means.std(ddof=1) / np.sqrt(replicates)),
                    "mean_ess_fraction": float(np.mean([r["ess_fraction"] for r in replicate_rows])),
                    "mean_lag1_autocorrelation": float(np.mean([r["lag1_autocorrelation"] for r in replicate_rows])),
                    "mean_batch_means_se": float(batch_se.mean()),
                    "mean_naive_iid_se": float(np.mean([r["naive_iid_se"] for r in replicate_rows])),
                    "naive_iid_interval_hit_rate_descriptive": float(np.mean([r["naive_iid_interval_hit_descriptive"] for r in replicate_rows])),
                    "batch_means_interval_hit_rate_descriptive": float(np.mean([r["batch_means_interval_hit_descriptive"] for r in replicate_rows])),
                    "mean_signed_first_last_drift_sd": float(np.mean([r["first_last_batch_drift_sd"] for r in replicate_rows])),
                    "mean_absolute_first_last_drift_sd": float(np.mean([r["absolute_first_last_batch_drift_sd"] for r in replicate_rows])),
                    "mean_abs_skewness": float(np.mean([abs(r["sample_skewness"]) for r in replicate_rows])),
                    "mean_abs_excess_kurtosis": float(np.mean([abs(r["sample_excess_kurtosis"]) for r in replicate_rows])),
                    "terminal_noise_variance": float(env.observation_noise_variance),
                    "mean_rollout_variance": float(np.mean([r["sample_variance"] for r in replicate_rows])),
                },
            })
    out = {
        "experiment": "persistent_uct_rollout_dependence_audit_v6_27",
        "classification": "development calibration diagnostic; not confirmatory or paper-scale replication",
        "design": {
            "depths": list(depths), "reward_models": list(models),
            "replicates_per_condition": replicates,
            "samples_per_replicate": samples, "batch_count": batches,
            "pst_height": 1, "leaf_state_action": ["0", "LEFT"],
            "uct_exploration": 0.5,
            "noise_parameters_are_variances": True,
        },
        "conditions": rows,
        "interpretation": (
            "UCT rollout sequences are adaptive. ESS, skewness/kurtosis, drift, and batch-means intervals are diagnostics, "
            "not proof of IID, Gaussianity, stationarity, or calibrated posterior coverage. Interval hit rates are "
            "descriptive proportions from only eight UCT seeds, not formal coverage estimates. Each condition fixes "
            "one latent environment and one selected leaf state-action."
        ),
    }
    target = Path(__file__).resolve().parents[1] / "results" / "dev" / "uct_rollout_dependence_audit_v6_27.json"
    target.write_text(json.dumps(out, indent=2) + "\n")
    for row in rows:
        print(row["depth"], row["reward_model"], json.dumps(row["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
