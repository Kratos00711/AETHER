"""Paired N=4 development sensitivity: historical MC32 vs exact finite-batch KG."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon
from triage.experiments.run_phase5_allocator_validation import run

ROOT = Path(__file__).resolve().parents[1]


def _paired(a, b, *, seed=940001, resamples=10000):
    left = {(r["seed"], r["method"]): r for r in a["records"]}
    right = {(r["seed"], r["method"]): r for r in b["records"]}
    keys = sorted(set(left) & set(right))
    output = {}
    for method in sorted({k[1] for k in keys}):
        common = [k for k in keys if k[1] == method]
        diffs = np.asarray([
            right[k]["mean_decision_regret"] - left[k]["mean_decision_regret"]
            for k in common
        ], dtype=float)
        rng = np.random.default_rng(seed + len(method))
        boot = rng.choice(diffs, size=(resamples, len(diffs)), replace=True).mean(axis=1)
        output[method] = {
            "contrast": "exact KG minus MC32",
            "n_pairs": len(diffs),
            "mean_regret_difference": float(diffs.mean()),
            "paired_bootstrap_95ci": [float(x) for x in np.quantile(boot, [0.025, 0.975])],
            "wilcoxon_p": float(wilcoxon(diffs).pvalue) if np.any(diffs != 0) else 1.0,
            "mean_exact_allocator_seconds": float(np.mean([right[k]["wallclock_seconds"] for k in common])),
            "mean_mc32_allocator_seconds": float(np.mean([left[k]["wallclock_seconds"] for k in common])),
            "exact_simulation_budget_preserved": bool(all(right[k]["exact_simulation_budget"] for k in common)),
            "mc32_simulation_budget_preserved": bool(all(left[k]["exact_simulation_budget"] for k in common)),
        }
    return output


def main():
    mc = run(str(ROOT / "configs/phase5/kg_sensitivity_mc32.yaml"), include_decision_log=False)
    exact = run(str(ROOT / "configs/phase5/kg_sensitivity_exact.yaml"), include_decision_log=False)
    paired = _paired(mc, exact)
    result = {
        "project": "AETHER", "framework": "TRIAGE",
        "phase": "P5 N=4 KG estimator sensitivity",
        "seed_role": "development_only", "test_seeds_used": False,
        "design": {
            "agent_count": int(mc["config"]["agent_counts"][0]),
            "paired_scenario_seeds": int(mc["config"]["n_seeds"]),
            "decision_epochs": int(mc["config"]["ticks"]),
            "policy_library": list(mc["config"]["policy_library"]),
            "batch_size": int(mc["config"]["batch_size"]),
            "per_agent_simulation_budget": int(mc["config"]["tick_budget_per_agent"]),
            "comparison": "Monte-Carlo KG with 32 samples versus exact enumeration of 5^4 outcomes per candidate action",
        },
        "paired_comparisons": paired,
        "mc32_summary": mc["summaries_by_N"]["4"],
        "exact_summary": exact["summaries_by_N"]["4"],
        "mc32_metadata": mc["metadata"],
        "exact_metadata": exact["metadata"],
        "mc32_records": mc["records"],
        "exact_records": exact["records"],
        "interpretation": (
            "Development-only sensitivity. Exact enumeration is the same finite-batch sample-mean KG estimator, "
            "not a full Bayesian posterior-update KG. Equal-budget constraints are checked. This small N=4 study "
            "does not replace or alter the historical P5 sustained study."
        ),
    }
    out = ROOT / "results/phase5/P5_KG_ESTIMATOR_SENSITIVITY.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"paired_comparisons": paired}, indent=2))


if __name__ == "__main__":
    main()
