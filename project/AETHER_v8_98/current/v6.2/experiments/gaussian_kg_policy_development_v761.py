"""Source-aligned independent-Normal KG policy development diagnostic.

Runs a bounded reproducibility check, not the 2008 paper's full experiment.
No confirmatory seed manifests are created or consumed.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np

from aether_v6.gaussian_kg_policy_v760 import run_gaussian_kg_episode

ROOT = Path(__file__).resolve().parents[1]
SEEDS = tuple(range(761_000, 761_256))
POLICIES = ("kg", "posterior_mean", "thompson", "uniform")
ARM_COUNTS = (2, 5)
HORIZON = 20


def _bootstrap_mean_ci(values, *, seed, draws=10_000):
    x = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    indices = rng.integers(0, len(x), size=(draws, len(x)))
    means = x[indices].mean(axis=1)
    return [float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))]


def main():
    rows = []
    for arms in ARM_COUNTS:
        episodes = {
            method: [run_gaussian_kg_episode(seed, method, arms=arms, horizon=HORIZON)
                     for seed in SEEDS]
            for method in POLICIES
        }
        for method in POLICIES:
            values = [r["terminal_opportunity_cost"] for r in episodes[method]]
            rows.append({
                "arms": arms,
                "policy": method,
                "n_development_worlds": len(SEEDS),
                "mean_terminal_opportunity_cost": float(np.mean(values)),
                "median_terminal_opportunity_cost": float(np.median(values)),
                "bootstrap_95_percentile_ci": _bootstrap_mean_ci(values, seed=761_000 + arms),
                "mean_cumulative_sampling_regret_secondary": float(np.mean([
                    r["cumulative_sampling_regret"] for r in episodes[method]
                ])),
            })
        kg = np.asarray([r["terminal_opportunity_cost"] for r in episodes["kg"]])
        for method in POLICIES[1:]:
            other = np.asarray([r["terminal_opportunity_cost"] for r in episodes[method]])
            diff = kg - other
            rows.append({
                "arms": arms,
                "paired_comparison": "KG_minus_" + method,
                "n_paired_development_worlds": len(SEEDS),
                "mean_paired_difference_terminal_cost": float(diff.mean()),
                "bootstrap_95_percentile_ci": _bootstrap_mean_ci(diff, seed=762_000 + arms),
            })
    payload = {
        "schema": "aether.gaussian-kg-policy-development.v1",
        "classification": "DEVELOPMENT_ONLY_NOT_PAPER_REPLICATION_NOT_CONFIRMATORY",
        "source": "Frazier, Powell & Dayanik (2008), SIAM JCO 47(5), 2410-2439",
        "source_url": "https://doi.org/10.1137/070693424",
        "source_aligned_model": {
            "independent_normal_arm_means": True,
            "common_known_normal_observation_noise_variance": True,
            "fixed_measurement_budget": HORIZON,
            "terminal_utility": "select arm with highest posterior mean",
        },
        "deviations_from_full_paper_experiment": [
            "256 development worlds per arm-count condition, not 100 problems x 100000 replications",
            "only KG, posterior-mean greedy, Thompson sampling and equal allocation included",
            "single declared prior/noise configuration; not the paper's full parameter study",
            "not a reproduction of the correlated-normal 2009 KG paper",
        ],
        "seeds": {"start": SEEDS[0], "end_inclusive": SEEDS[-1], "count": len(SEEDS),
                  "namespace": "v7.61 development-only; disjoint from confirmatory namespaces"},
        "conditions": {"arm_counts": list(ARM_COUNTS), "horizon": HORIZON,
                       "prior_mean": 0.0, "prior_variance": 1.0,
                       "observation_noise_variance": 1.0},
        "results": rows,
        "confirmatory_authorization": False,
        "gate_promotion": False,
    }
    out = ROOT / "results/dev/gaussian_kg_policy_development_v761.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(out)
    for row in rows:
        if "policy" in row:
            print(row["arms"], row["policy"], row["mean_terminal_opportunity_cost"], row["bootstrap_95_percentile_ci"])
        else:
            print(row["arms"], row["paired_comparison"], row["mean_paired_difference_terminal_cost"], row["bootstrap_95_percentile_ci"])


if __name__ == "__main__":
    main()
