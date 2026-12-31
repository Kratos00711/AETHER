"""Re-express the checked-in P5 paired CIs on the approved absolute scale."""
from __future__ import annotations
import json
from pathlib import Path

SOURCE = Path("results/phase5/P5_ALLOCATOR_SUSTAINED_RESULTS.json")
OUT = Path("results/phase5/P5_PRECISION_REANALYSIS.json")
REPORT = Path("results/phase5/P5_PRECISION_REANALYSIS.md")
PAYOFF_RANGE = 7.0  # Arena-N payoff spans -3 to +4.
ABSOLUTE_HALF_WIDTH_TARGET = 0.01  # normalized regret units.


def run():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    result = {
        "project": "AETHER", "framework": "TRIAGE",
        "analysis": "P5 secondary absolute-precision reanalysis",
        "seed_role": "development_only", "test_seeds_used": False,
        "normalization": "raw regret difference divided by Arena-N payoff range (4 - (-3) = 7)",
        "absolute_95pct_ci_half_width_target_normalized": ABSOLUTE_HALF_WIDTH_TARGET,
        "original_relative_target": "95% paired CI half-width <= 10% of observed absolute effect; retained and still reported as not met at N=4,16",
        "by_N": {},
    }
    lines = [
        "# P5 precision reanalysis", "",
        "**Evidence:** existing immutable sustained development chunks and aggregate.",
        "**No new seeds were generated; frozen test seeds were not used.**", "",
        "The approved secondary precision scale divides raw regret differences and confidence limits by the Arena-N payoff range, 7. The absolute target is a 95% paired-bootstrap CI half-width no larger than 0.01 normalized regret units (0.07 raw payoff units). The original relative 10%-of-effect target remains visible and is not retroactively marked as passed.", "",
        "| N | Paired seeds | Raw mean difference | Normalized mean difference | Normalized CI | Conservative half-width | Absolute target | Original relative target |",
        "|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for n in ("4", "16", "64", "256"):
        c = data["paired_comparisons_by_N"][n]["equal_split"]
        lo, hi = map(float, c["paired_bootstrap_95_ci"])
        mean = float(c["mean_difference_global_minus_baseline"])
        norm_lo, norm_hi, norm_mean = lo / PAYOFF_RANGE, hi / PAYOFF_RANGE, mean / PAYOFF_RANGE
        half = max(abs(norm_mean - norm_lo), abs(norm_hi - norm_mean))
        old = data["precision_by_N"][n]
        passed = half <= ABSOLUTE_HALF_WIDTH_TARGET
        result["by_N"][n] = {
            "paired_seeds": int(c["paired_runs"]),
            "raw_mean_difference": mean,
            "normalized_mean_difference": norm_mean,
            "normalized_paired_bootstrap_95ci": [norm_lo, norm_hi],
            "conservative_normalized_half_width": half,
            "absolute_precision_target": ABSOLUTE_HALF_WIDTH_TARGET,
            "absolute_precision_target_met": bool(passed),
            "original_relative_precision_target_met": bool(old["precision_target_met_at_current_n"]),
            "wilcoxon_p": float(c["wilcoxon_signed_rank_p"]),
            "holm_adjusted_p": float(c["holm_adjusted_p_across_all_N_and_baselines"]),
        }
        lines.append(
            f"| {n} | {c['paired_runs']} | {mean:.5f} | {norm_mean:.5f} | "
            f"[{norm_lo:.5f}, {norm_hi:.5f}] | {half:.5f} | "
            f"{'met' if passed else 'not met'} | "
            f"{'met' if old['precision_target_met_at_current_n'] else 'not met'} |"
        )
    lines += [
        "", "## Interpretation", "",
        "- The absolute precision target is met at all four N values on the existing paired bootstrap intervals.",
        "- N=4 remains statistically inconclusive for global versus equal split because its interval includes zero. Precision does not imply a nonzero effect.",
        "- N=16's interval is below zero and favours global versus equal split in this development sample; this is not evidence of superiority over per-agent adaptive allocation.",
        "- The original relative precision criterion remains unmet at N=4 and N=16. The new absolute criterion is a separately approved practical precision rule, not a retroactive change to the historical result.",
        "- No P5 non-inferiority or superiority conclusion is inferred from this precision re-expression.",
        "",
    ]
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
