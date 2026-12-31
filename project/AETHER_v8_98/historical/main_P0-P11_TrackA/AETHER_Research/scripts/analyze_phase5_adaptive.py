"""Reproduce the N=64 global-vs-local-adaptive diagnostic from P5 results."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results/phase5/P5_ALLOCATOR_SUSTAINED_RESULTS.json"
OUT = ROOT / "docs/phase5/PHASE5_N64_ADAPTIVE_DIAGNOSTIC.md"


def weighted_agent_rows(rows: list[dict], method: str) -> list[dict]:
    return [r for r in rows if r["N"] == 64 and r["method"] == method and r["decisions"] > 0]


def main() -> None:
    result = json.loads(RESULTS.read_text(encoding="utf-8"))
    rows = result["agent_diagnostics"]
    global_rows = weighted_agent_rows(rows, "global_think_heap")
    local_rows = weighted_agent_rows(rows, "per_agent_adaptive_equal_share")
    if len(global_rows) != 64 or len(local_rows) != 64:
        raise RuntimeError("expected one aggregated diagnostic row per N=64 agent and method")

    def weighted_mean(method_rows: list[dict], key: str) -> float:
        weights = np.asarray([r["decisions"] for r in method_rows], dtype=float)
        values = np.asarray([r[key] for r in method_rows], dtype=float)
        return float(np.average(values, weights=weights))

    def corr(method_rows: list[dict], x_key: str, y_key: str) -> tuple[float, float]:
        x = [r[x_key] for r in method_rows]
        y = [r[y_key] for r in method_rows]
        out = spearmanr(x, y)
        return float(out.statistic), float(out.pvalue)

    global_summary = result["summaries_by_N"]["64"]["global_think_heap"]
    local_summary = result["summaries_by_N"]["64"]["per_agent_adaptive_equal_share"]
    paired = result["paired_comparisons_by_N"]["64"]["per_agent_adaptive_equal_share"]
    sims_rho, sims_p = corr(global_rows, "mean_simulations_per_decision", "mean_regret")
    index_rho, index_p = corr(global_rows, "mean_discounted_think_index", "mean_regret")

    lines = [
        "# P5 N=64 — Global allocator vs per-agent adaptive diagnostic",
        "",
        "This is a descriptive development-seed diagnostic. It is not a causal",
        "test of why one allocation rule wins, and it does not use frozen test seeds.",
        "",
        "## Aggregate comparison",
        "",
        "| Metric | Global heap | Per-agent adaptive equal share |",
        "|---|---:|---:|",
        f"| Mean decision regret | {global_summary['mean_decision_regret']:.6f} | {local_summary['mean_decision_regret']:.6f} |",
        f"| Mean simulations per decision | {weighted_mean(global_rows, 'mean_simulations_per_decision'):.4f} | {weighted_mean(local_rows, 'mean_simulations_per_decision'):.4f} |",
        f"| Mean CRR | {weighted_mean(global_rows, 'mean_crr'):.4f} | {weighted_mean(local_rows, 'mean_crr'):.4f} |",
        f"| Mean Jain allocation fairness | {global_summary['mean_jain_simulation_fairness']:.4f} | {local_summary['mean_jain_simulation_fairness']:.4f} |",
        "",
        "Paired global-minus-local regret difference: "
        f"{paired['mean_difference_global_minus_baseline']:.6f}; 95% paired bootstrap CI "
        f"{paired['paired_bootstrap_95_ci']}; Cohen's dz "
        f"{paired['cohens_dz_paired']}; Wilcoxon p {paired['wilcoxon_signed_rank_p']}; "
        f"Holm-adjusted p {paired['holm_adjusted_p_across_all_N_and_baselines']}",
        "",
        "## Agent-level association checks",
        "",
        f"- Global mean simulations per decision vs mean agent regret: Spearman rho={sims_rho:.4f}, p={sims_p:.4f}.",
        f"- Global mean discounted THINK index vs mean agent regret: Spearman rho={index_rho:.4f}, p={index_p:.4f}.",
        "",
        "## Interpretation boundary",
        "",
        "The global allocator intentionally concentrates extra batches on agents with",
        "larger estimated CRR-discounted KG indices. If its Jain fairness is lower",
        "while regret is similar to the local equal-share baseline, the data are",
        "consistent with the local method benefiting from more even coverage. The",
        "agent-level correlations are descriptive and confounded by policy and state",
        "difficulty; they do not establish that concentration causes higher regret.",
        "A near-zero paired difference should be described as no clear difference,",
        "not as a proven win for either method.",
        "",
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
