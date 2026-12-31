"""Reproduce the development-only BMPS aggregate power sensitivity.

This reads the saved v949 development variance pilot, never generates seeds,
and writes no means, effect estimates, or confirmatory results.
"""
from __future__ import annotations

import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

from scipy.stats import chi2, nct, t


def calculate() -> dict:
    root = Path(__file__).resolve().parents[1]
    source = root / "publication" / "development_pilots" / "v949_bmps_fullgrid_variance" / "DEVELOPMENT_VARIANCE_RESULT.json"
    data = json.loads(source.read_text(encoding="utf-8"))
    paired = defaultdict(list)
    for row in data["outcome_rows"]:
        paired[(int(row["arms"]), float(row["cost"]))].append(
            float(row["paired_depth2_minus_bmps"])
        )

    mde = 0.01
    target_power = 0.80
    alpha_tests = 0.05 / 4  # conservative Holm worst case across 4 arm counts
    alpha_variance = 0.05 / 28  # simultaneous upper variance bounds for 28 cells
    per_arm = []
    for arms in (2, 3, 4, 5):
        upper_variances = []
        degrees = []
        for cost in data["costs"]:
            values = paired[(arms, float(cost))]
            n = len(values)
            df = n - 1
            mean = sum(values) / n
            sample_variance = sum((v - mean) ** 2 for v in values) / df
            upper_variance = df * sample_variance / chi2.ppf(alpha_variance, df)
            upper_variances.append(upper_variance)
            degrees.append(df)

        # Variance of an equally weighted mean across the seven independent
        # cost-stratum means, with N pairs per stratum.
        aggregate_variance_per_n = sum(upper_variances) / (len(upper_variances) ** 2)
        df_aggregate = sum(upper_variances) ** 2 / sum(
            variance**2 / df for variance, df in zip(upper_variances, degrees)
        )
        critical = t.ppf(1 - alpha_tests / 2, df_aggregate)

        def power(n_pairs_per_cost: int) -> float:
            ncp = mde * math.sqrt(n_pairs_per_cost / aggregate_variance_per_n)
            return float(
                nct.cdf(-critical, df_aggregate, ncp)
                + nct.sf(critical, df_aggregate, ncp)
            )

        low, high = 2, 2
        while power(high) < target_power:
            high *= 2
        low = high // 2
        while low < high:
            mid = (low + high) // 2
            if power(mid) >= target_power:
                high = mid
            else:
                low = mid + 1
        per_arm.append({
            "arms": arms,
            "paired_sd_aggregate_upper": math.sqrt(aggregate_variance_per_n),
            "satterthwaite_df": df_aggregate,
            "minimum_n_per_cost_for_80pct": low,
            "power_at_n_2000": power(2000),
        })

    return {
        "schema": "aether.bmps-aggregate-power-development-sensitivity.v1",
        "classification": "development_variance_only_planning_not_confirmatory",
        "source_result_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "source_manifest_sha256": data["manifest_sha256"],
        "source_pilot_pairs_per_cell": 32,
        "arms": [2, 3, 4, 5],
        "costs": data["costs"],
        "primary_estimand": "within each arm count, equal-weight mean over seven cost-specific paired mean differences in posterior-expected net reward (depth2 minus BMPS)",
        "mde_absolute_utility": mde,
        "mde_basis": "owner-delegated local planning choice; one-hundredth absolute utility unit, carried forward from existing v9.17 project design but not independently validated as a BMPS domain threshold",
        "test_alpha": "two-sided family-wise .05, conservative Bonferroni alpha .0125 for power across four arm-count primary tests; final analysis uses Holm across the four tests",
        "variance_upper_bound": "one-sided family-wise 95% chi-square upper variance bound per each of 28 arm-count × cost cells using Bonferroni .05/28, propagated to the equal-weight cost aggregate",
        "power_target": target_power,
        "method": "noncentral-t approximation using aggregate variance upper bound and Satterthwaite degrees of freedom; independent development worlds across cost cells",
        "minimum_n_by_arms": per_arm,
        "planned_n_per_arm_cost_cell": 2000,
        "planned_total_paired_worlds": 56000,
        "planned_power_at_n_2000": {str(row["arms"]): row["power_at_n_2000"] for row in per_arm},
        "notes": [
            "No pilot mean or superiority result was inspected for this calculation.",
            "Cost-specific contrasts are secondary/descriptive; primary inference is the equal-weight cost aggregate within each arm count.",
            "N=2000 retains the source-reported per-condition test budget as a floor and exceeds the computed sensitivity requirement for all four arm counts.",
            "Power remains model-dependent and does not resolve source fidelity, missingness, resource parity, seed disjointness, or execution authorization.",
        ],
    }


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "publication" / "development_power_plans" / "BMPS_AGGREGATE_POWER_PLAN_20261207.json"
    result = calculate()
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(out), "per_arm": result["minimum_n_by_arms"]}, indent=2))
