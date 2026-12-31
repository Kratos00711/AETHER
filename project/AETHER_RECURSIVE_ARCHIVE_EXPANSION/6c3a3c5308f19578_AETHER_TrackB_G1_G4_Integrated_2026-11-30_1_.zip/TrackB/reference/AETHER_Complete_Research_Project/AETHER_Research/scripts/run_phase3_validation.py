"""Run reproducible Phase 3 multi-step fixed-continuation diagnostics."""
from __future__ import annotations
import json
import platform
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aether.envs import T1Config
from aether.estimators import build_multistep_rollout_table, diagnose_multistep_table


def main() -> None:
    rows = []
    for horizon in (2, 3):
        cfg = T1Config(horizon=horizon, prior=(1.2, 1.0, 0.9))
        for n_rollouts in (16, 64, 256):
            table = build_multistep_rollout_table(
                cfg, horizon=horizon, n_models=64, n_rollouts=n_rollouts,
                seed=20261127 + 100 * horizon + n_rollouts,
            )
            d = diagnose_multistep_table(table)
            rows.append({
                "horizon": horizon, "posterior_models": 64,
                "rollouts_per_model_action": n_rollouts,
                "mean_absolute_q_error": d.mean_absolute_q_error,
                "conditional_rollout_regret": d.conditional_rollout_regret,
                "selection_error_rate": d.selection_error_rate,
                "mean_off_diagonal_covariance": d.mean_off_diagonal_covariance,
                "exact_posterior_sample_q": d.exact_posterior_sample_q,
                "estimated_posterior_sample_q": d.estimated_posterior_sample_q,
            })
    report = {
        "python": platform.python_version(), "numpy": np.__version__,
        "seed_base": 20261127,
        "continuation_policy": "posterior_predictive_greedy_after_forced_root_action",
        "exact_conditional_q": "enumerated over all opponent-response branches",
        "posterior_integration": "finite posterior Monte Carlo; results conditional on sampled models",
        "grid": rows,
    }
    out = ROOT / "docs/phase3/PHASE3_RESULTS.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# AETHER Phase 3 measured diagnostics", "",
        f"- Python: `{report['python']}`", f"- NumPy: `{report['numpy']}`",
        "- Posterior models per cell: 64",
        "- Continuation: posterior-predictive greedy after the forced root action",
        "- Exact conditional Q: exhaustive response-branch expectation",
        "- Posterior integration: finite Monte Carlo, not an analytic integral", "",
        "| Horizon | Rollouts/model/action | Mean abs Q error | Conditional rollout regret | Selection error rate | Mean off-diagonal covariance |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r['horizon']} | {r['rollouts_per_model_action']} | "
            f"{r['mean_absolute_q_error']:.6f} | {r['conditional_rollout_regret']:.6f} | "
            f"{r['selection_error_rate']:.4f} | {r['mean_off_diagonal_covariance']:.6f} |"
        )
    lines += [
        "", "The regret is evaluated using exact conditional Q averaged over the same finite posterior-model sample. "
        "It isolates trajectory Monte Carlo error from posterior integration error. The finite posterior-model "
        "sample itself is not an exact posterior integral.", "",
        "These are fixed-policy estimator diagnostics, not Bayes-optimal episode regret and not evidence "
        "that AETHER's eventual controller improves performance.",
    ]
    (ROOT / "docs/phase3/PHASE3_VALIDATION.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
