"""Run reproducible Phase 2 estimator diagnostics on the T1 one-step benchmark."""
from __future__ import annotations
import json
import platform
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aether.envs import T1Config
from aether.estimators import (build_rollout_table, estimate_evpi, computational_regret_from_rollouts,
                               posterior_mean_action_values)


def main() -> None:
    cfg = T1Config(horizon=1)
    rng = np.random.default_rng(20261127)
    reference_theta = rng.dirichlet(np.asarray(cfg.prior), size=(200_000, 3))
    evpi = estimate_evpi(reference_theta, cfg)
    # Repeated independent posterior samples quantify estimator variability against
    # the large-sample numerical reference (not an analytic ground truth).
    repeated = {"plugin": [], "nested_mc": [], "split_sample": []}
    for rep in range(100):
        rep_theta = np.random.default_rng(31000 + rep).dirichlet(
            np.asarray(cfg.prior), size=(2048, 3))
        estimate = estimate_evpi(rep_theta, cfg)
        repeated["plugin"].append(estimate.plugin)
        repeated["nested_mc"].append(estimate.nested_mc)
        repeated["split_sample"].append(estimate.split_sample)
    repeated_summary = {}
    for name, values in repeated.items():
        array = np.asarray(values, dtype=np.float64)
        repeated_summary[name] = {
            "mean": float(array.mean()),
            "bias_vs_numerical_reference": float(array.mean() - evpi.nested_mc),
            "rmse_vs_numerical_reference": float(np.sqrt(np.mean((array - evpi.nested_mc) ** 2))),
            "standard_deviation": float(array.std(ddof=1)),
        }

    # Use an asymmetric prior for the R_comp grid. Under the symmetric default
    # prior and cyclic payoff, all root posterior-predictive action values tie,
    # making root-action computational regret identically zero and uninformative.
    comp_cfg = T1Config(horizon=1, prior=(1.1, 1.0, 1.0))
    rows = []
    exact_qbar = posterior_mean_action_values(comp_cfg)
    for n_models in (256, 1024):
        for n_rollouts in (8, 32, 128):
            regrets, q_errors, covariances = [], [], []
            for rep in range(30):
                table = build_rollout_table(
                    comp_cfg, n_models=n_models, n_rollouts=n_rollouts,
                    seed=20261127 + 100_000 * n_models + 1_000 * n_rollouts + rep)
                regrets.append(computational_regret_from_rollouts(table, comp_cfg))
                estimated_qbar = table.rollout_means.mean(axis=0)
                q_errors.append(float(np.abs(estimated_qbar - exact_qbar).mean()))
                covariances.append(float(np.mean([
                    table.covariance[:, 0, 1].mean(), table.covariance[:, 0, 2].mean(),
                    table.covariance[:, 1, 2].mean()])))
            regrets = np.asarray(regrets)
            rows.append({
                "posterior_models": n_models,
                "rollouts_per_model": n_rollouts,
                "independent_repeats": 30,
                "mean_computational_regret": float(regrets.mean()),
                "std_computational_regret": float(regrets.std(ddof=1)),
                "selection_error_rate": float(np.mean(regrets > 1e-12)),
                "mean_absolute_posterior_predictive_q_error": float(np.mean(q_errors)),
                "mean_off_diagonal_action_covariance": float(np.mean(covariances)),
            })
    report = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "seed": 20261127,
        "evpi_reference_samples": len(reference_theta),
        "evpi_repeated_100_runs_n2048": repeated_summary,
        "evpi": {
            "plugin": evpi.plugin,
            "nested_mc_reference": evpi.nested_mc,
            "two_half_replication": evpi.split_sample,
            "posterior_mean_q": evpi.posterior_mean_q,
            "reference_is_analytic": False,
        },
        "computational_regret_config": {"prior": list(comp_cfg.prior), "payoff": [list(row) for row in comp_cfg.payoff]},
        "rollout_grid": rows,
    }
    out_json = ROOT / "docs/phase2/PHASE2_RESULTS.json"
    out_json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = ["# AETHER Phase 2 measured diagnostics", "",
             f"- Python: `{report['python']}`", f"- NumPy: `{report['numpy']}`",
             "- Seed: `20261127`", "- EVPI reference: 200,000 posterior model draws (numerical, not analytic).", "",
             "## EVPI estimator comparison", "",
             "| Estimator | Estimate |", "|---|---:|",
             f"| Plug-in | {evpi.plugin:.8f} |",
             f"| Nested Monte Carlo reference | {evpi.nested_mc:.8f} |",
             f"| Two-half replication | {evpi.split_sample:.8f} |", "",
             "The plug-in estimate is zero in this benchmark because replacing the uncertain opponent model with its posterior mean removes the variation that EVPI measures. The nested estimate is a finite-sample Monte Carlo reference, not an exact integral.", "",
             "### Repeated-sample estimator diagnostics (100 independent runs, 2,048 models/run)", "",
             "| Estimator | Mean | Bias vs. large-sample reference | RMSE | SD |",
             "|---|---:|---:|---:|---:|"]
    for name, label in (("plugin", "Plug-in"), ("nested_mc", "Nested Monte Carlo"), ("split_sample", "Two-half replication")):
        r = repeated_summary[name]
        lines.append(f"| {label} | {r['mean']:.6f} | {r['bias_vs_numerical_reference']:.6f} | {r['rmse_vs_numerical_reference']:.6f} | {r['standard_deviation']:.6f} |")
    lines += ["",
             "## Posterior-predictive computational regret", "",
             "This grid uses a near-symmetric Dirichlet prior (1.1,1,1), because the symmetric default prior with cyclic payoff creates a three-way root tie and therefore cannot reveal root-action selection regret. Each cell is 30 independent finite-estimator runs. The planner selects one root action from rollout estimates averaged across posterior models; regret is evaluated against exact posterior-predictive action values. This is R_comp, not regret against a clairvoyant who knows each sampled theta.", "",
             "| Posterior models | Rollouts/model/action | Repeats | Mean R_comp | SD | Selection error rate | Mean abs. Qbar error | Mean off-diagonal covariance |",
             "|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        lines.append(f"| {r['posterior_models']} | {r['rollouts_per_model']} | {r['independent_repeats']} | {r['mean_computational_regret']:.6f} | {r['std_computational_regret']:.6f} | {r['selection_error_rate']:.4f} | {r['mean_absolute_posterior_predictive_q_error']:.6f} | {r['mean_off_diagonal_action_covariance']:.6f} |")
    lines += ["", "## Interpretation and limits", "",
              "1. Conditional action values are computed exactly for each sampled opponent model.",
              "2. Root-action computational regret is `max_a Qbar_a - Qbar_argmax(Qbar_hat)`, evaluated against exact posterior-predictive values. It excludes EVPI and is not regret against a clairvoyant who knows theta.",
              "3. Common random numbers pair action outcomes within each model/replicate. The full 3x3 covariance matrix is retained per model.",
              "4. Posterior model uncertainty and finite-rollout noise are represented separately: theta is sampled first; rollout outcomes are then sampled conditional on theta.",
              "5. This is a one-step fixed-continuation estimator benchmark. It is not the multi-step Phase-1 Bayes-optimal episode policy, and it does not validate PROBE or the full CRR controller.",
              "6. The split-sample field is a two-half replication diagnostic. Because conditional Q and the posterior-mean baseline are analytic here, averaging the two half estimates is algebraically identical to the pooled nested-MC estimate; it is not an independent bias correction.",
              "7. EVPI's numerical reference is based on 200,000 posterior draws. Exact posterior integration of the maximum of the three action values is not yet implemented.",
              "", "Machine-readable results: `PHASE2_RESULTS.json`.", ""]
    out_md = ROOT / "docs/phase2/PHASE2_VALIDATION.md"
    out_md.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:18]))
    print(f"\nWrote {out_md.relative_to(ROOT)} and {out_json.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
