"""Exploratory summaries of the saved v949 BMPS/depth-2 pilot.

Reads saved development outcomes only. It generates no seeds and runs no policy
or experiment. Intervals are descriptive and are not confirmatory inference.
"""
from __future__ import annotations

import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

from scipy.stats import t


def _mean(values):
    return sum(values) / len(values)


def _variance(values):
    m = _mean(values)
    return sum((v - m) ** 2 for v in values) / (len(values) - 1)


def _summary(values, *, alpha=0.05):
    n = len(values)
    m = _mean(values)
    sd = math.sqrt(_variance(values)) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n > 1 else 0.0
    q = float(t.ppf(1 - alpha / 2, n - 1)) if n > 1 else 0.0
    ordered = sorted(values)
    median = (ordered[(n - 1) // 2] + ordered[n // 2]) / 2
    return {"n": n, "mean": m, "sd": sd, "se": se,
            "ci_low": m - q * se, "ci_high": m + q * se,
            "median": median, "min": min(values), "max": max(values),
            "positive": sum(v > 1e-12 for v in values),
            "negative": sum(v < -1e-12 for v in values),
            "ties_1e_12": sum(abs(v) <= 1e-12 for v in values)}


def _stratified_mean(strata, *, alpha=0.05):
    """Equal-weight cell means and independent-stratum Welch interval."""
    k = len(strata)
    means = [_mean(v) for v in strata]
    contributions = [_variance(v) / len(v) for v in strata]
    estimate = _mean(means)
    variance = sum(contributions) / (k * k)
    df = sum(contributions) ** 2 / sum(
        c * c / (len(values) - 1) for c, values in zip(contributions, strata)
    )
    se = math.sqrt(variance)
    q = float(t.ppf(1 - alpha / 2, df))
    return {"strata": k, "n_per_stratum": [len(v) for v in strata],
            "estimate": estimate, "se": se, "df_satterthwaite": df,
            "ci_low": estimate - q * se, "ci_high": estimate + q * se,
            "stratum_means": means}


def analyze() -> tuple[dict, str]:
    root = Path(__file__).resolve().parents[1]
    src = root / "publication" / "development_pilots" / "v949_bmps_fullgrid_variance" / "DEVELOPMENT_VARIANCE_RESULT.json"
    data = json.loads(src.read_text(encoding="utf-8"))
    rows = data["outcome_rows"]
    costs = [float(v) for v in data["costs"]]
    arms = [int(v) for v in data["arms"]]
    families = {
        "posterior_expected_net_reward": "paired_depth2_minus_bmps",
        "latent_world_net_reward": None,
    }
    for row in rows:
        row["paired_latent_world_depth2_minus_bmps"] = (
            float(row["depth2_latent_world_net_reward"])
            - float(row["bmps_latent_world_net_reward"])
        )
    families["latent_world_net_reward"] = "paired_latent_world_depth2_minus_bmps"

    by_cell = defaultdict(list)
    for row in rows:
        by_cell[(int(row["arms"]), float(row["cost"]))].append(row)

    result = {
        "schema": "aether.saved-development-comparison-analysis.v950",
        "classification": "exploratory_development_comparison_not_confirmatory",
        "outcomes_source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
        "source_manifest_sha256": data["manifest_sha256"],
        "protocol_sha256": data["protocol_sha256"],
        "n_total_paired_worlds": len(rows),
        "arms": arms,
        "costs": costs,
        "replicates_per_cell": 32,
        "mde_reference": 0.01,
        "mde_status": "delegated local planning threshold, not validated BMPS scientific threshold",
        "primary_metric": "posterior_expected_net_reward",
        "secondary_metric": "latent_world_net_reward",
        "delta_direction": "depth2_candidate_minus_BMPS; positive favors local depth-2 candidate",
        "cell_summaries": {},
        "arm_aggregates": {},
        "cost_aggregates": {},
        "overall_aggregate": {},
        "computation_and_cost_summary": {},
        "limits": [
            "This is a post-hoc analysis of a 32-pair-per-cell development variance pilot; it is not confirmatory.",
            "No new seeds, policy executions, or experiments were generated.",
            "Pointwise cell intervals are exploratory; familywise cell intervals use Bonferroni over 28 cells.",
            "Arm aggregates weight the seven cost cells equally; the four primary arm aggregates use a Bonferroni 95% interval as a conservative familywise display.",
            "Results compare only this local BMPS implementation and the bounded depth-2 candidate, not the full THINK-PROBE-ACT framework or all published methods.",
            "The pilot used MC512 for BMPS; decision stability and source fidelity are not settled by this analysis.",
        ],
    }

    for metric, diff_key in families.items():
        cell_rows = {}
        for k in arms:
            for cost in costs:
                cell = by_cell[(k, cost)]
                diffs = [float(row[diff_key]) for row in cell]
                cell_rows[f"k={k};cost={cost:.10g}"] = {
                    "arms": k, "cost": cost, **_summary(diffs),
                    "familywise_95_ci_28_cells": _summary(diffs, alpha=0.05 / 28),
                }
        arm_rows = {}
        for k in arms:
            strata = [[float(r[diff_key]) for r in by_cell[(k, cost)]] for cost in costs]
            point = _stratified_mean(strata, alpha=0.05)
            adjusted = _stratified_mean(strata, alpha=0.05 / 4)
            arm_rows[str(k)] = {
                **point,
                "familywise_95_ci_four_arm_tests": {
                    "ci_low": adjusted["ci_low"], "ci_high": adjusted["ci_high"],
                    "alpha_bonferroni": 0.05 / 4,
                },
                "all_cost_stratum_means": point["stratum_means"],
            }
        cost_rows = {}
        for cost in costs:
            strata = [[float(r[diff_key]) for r in by_cell[(k, cost)]] for k in arms]
            cost_rows[f"{cost:.10g}"] = _stratified_mean(strata, alpha=0.05)
        all_strata = [
            [float(r[diff_key]) for r in by_cell[(k, cost)]]
            for k in arms for cost in costs
        ]
        overall = _stratified_mean(all_strata, alpha=0.05)
        result["cell_summaries"][metric] = cell_rows
        result["arm_aggregates"][metric] = arm_rows
        result["cost_aggregates"][metric] = cost_rows
        result["overall_aggregate"][metric] = overall

    for name, field in (("bmps_computations", "bmps_computations"),
                        ("depth2_computations", "depth2_computations"),
                        ("bmps_cost_spent", "bmps_cost_spent"),
                        ("depth2_cost_spent", "depth2_cost_spent")):
        vals = [float(row[field]) for row in rows]
        result["computation_and_cost_summary"][name] = {
            "mean": _mean(vals), "median": sorted(vals)[len(vals)//2],
            "min": min(vals), "max": max(vals),
        }

    lines = [
        "# Exploratory BMPS vs depth-2 comparison",
        "",
        "**Classification:** exploratory analysis of saved development outcomes only. No new seeds or runs were created. These results are not confirmatory and do not establish superiority.",
        "",
        f"- Paired synthetic worlds: {len(rows)} (32 per cell; 4 arm counts × 7 costs).",
        f"- Source manifest SHA-256: `{data['manifest_sha256']}`; exact-literal overlap in the source pilot: {data['inventory_exact_literal_overlap']}.",
        "- Methods: local BMPS feature-linear policy vs bounded Bellman lookahead depth-2; shared latent Beta world and per-arm potential outcomes.",
        "- Primary outcome for this local protocol: posterior-expected net reward. Secondary: latent-world net reward.",
        "- Differences are depth-2 minus BMPS; positive values favor the local depth-2 candidate.",
        "- Intervals below are exploratory paired-t intervals. Cell intervals are shown both pointwise and Bonferroni-adjusted across 28 cells; arm aggregates are equal-weight means across costs with four-test Bonferroni intervals.",
        "",
        "## Arm-count primary aggregates: posterior-expected net reward",
        "",
        "| Arms | Estimate | Pointwise 95% interval | Four-test Bonferroni 95% interval | Paired SD by cost stratum (n=32 each) |",
        "|---:|---:|---:|---:|---|",
    ]
    for k in arms:
        a = result["arm_aggregates"]["posterior_expected_net_reward"][str(k)]
        c = a["familywise_95_ci_four_arm_tests"]
        means = ", ".join(f"{v:+.4f}" for v in a["stratum_means"])
        lines.append(f"| {k} | {a['estimate']:+.5f} | [{a['ci_low']:+.5f}, {a['ci_high']:+.5f}] | [{c['ci_low']:+.5f}, {c['ci_high']:+.5f}] | {means} |")

    lines += [
        "",
        "## Cost-by-arm results: posterior-expected net reward",
        "",
        "| Arms | Cost | Mean difference | Paired SD | Pointwise 95% interval | 28-cell Bonferroni 95% interval | Wins / losses / ties |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for k in arms:
        for cost in costs:
            a = result["cell_summaries"]["posterior_expected_net_reward"][f"k={k};cost={cost:.10g}"]
            b = a["familywise_95_ci_28_cells"]
            lines.append(f"| {k} | {cost:.7g} | {a['mean']:+.5f} | {a['sd']:.5f} | [{a['ci_low']:+.5f}, {a['ci_high']:+.5f}] | [{b['ci_low']:+.5f}, {b['ci_high']:+.5f}] | {a['positive']} / {a['negative']} / {a['ties_1e_12']} |")

    for metric, title in (("latent_world_net_reward", "Latent-world net reward"),):
        lines += ["", f"## {title} (secondary)", "",
                  "| Arms | Equal-weight mean difference over costs | Pointwise 95% interval | Four-test Bonferroni 95% interval |",
                  "|---:|---:|---:|---:|"]
        for k in arms:
            a = result["arm_aggregates"][metric][str(k)]
            b = a["familywise_95_ci_four_arm_tests"]
            lines.append(f"| {k} | {a['estimate']:+.5f} | [{a['ci_low']:+.5f}, {a['ci_high']:+.5f}] | [{b['ci_low']:+.5f}, {b['ci_high']:+.5f}] |")

    lines += ["", "## Resource-use proxies recorded in the outcome pilot", "",
              "| Method | Mean computation actions | Median | Range | Mean cost spent |",
              "|---|---:|---:|---:|---:|"]
    for method, comp, spend in (("BMPS", "bmps_computations", "bmps_cost_spent"),
                                ("Depth-2", "depth2_computations", "depth2_cost_spent")):
        c = result["computation_and_cost_summary"][comp]
        s = result["computation_and_cost_summary"][spend]
        lines.append(f"| {method} | {c['mean']:.2f} | {c['median']:.0f} | {c['min']:.0f}–{c['max']:.0f} | {s['mean']:.5f} |")
    lines += ["", "## Reading this result", "",
              "The arm-count rows are equal-weight aggregates over the seven cost conditions, matching the delegated local planning estimand. Cost-specific intervals are post-hoc descriptive and are not a new preregistered family of tests. The local 0.01 MDE is a planning choice; the pilot does not validate it as a scientifically meaningful threshold.",
              "",
              "The posterior metric evaluates the posterior-selected arm’s expected reward minus computation costs. The latent-world metric uses the same simulated worlds but evaluates the selected arm against its latent mean; it is secondary and can disagree with the posterior metric. The depth-2 policy is a bounded local approximation; it is not a full THINK–PROBE–ACT controller. BMPS uses 512 Monte Carlo samples per decision in this pilot, and the project’s separate stability audit found that this budget does not guarantee stable actions.",
              "",
              "Do not interpret this as confirmatory evidence, a publication-ready superiority result, an exact BMPS paper reproduction, or a comparison against all relevant alternatives. The v9.17 Track B result is a separate historical task and is summarized separately in the prerequisite dossier."]
    return result, "\n".join(lines) + "\n"


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    outdir = root / "publication" / "development_comparisons" / "v950_bmps_depth2_vs_bmps"
    outdir.mkdir(parents=True, exist_ok=True)
    result, markdown = analyze()
    (outdir / "EXPLORATORY_COMPARISON.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (outdir / "EXPLORATORY_COMPARISON.md").write_text(markdown, encoding="utf-8")
    print(json.dumps({
        "output": str(outdir),
        "posterior_expected_arm_aggregates": result["arm_aggregates"]["posterior_expected_net_reward"],
        "overall_posterior_expected": result["overall_aggregate"]["posterior_expected_net_reward"],
        "overall_latent_world": result["overall_aggregate"]["latent_world_net_reward"],
    }, indent=2))
