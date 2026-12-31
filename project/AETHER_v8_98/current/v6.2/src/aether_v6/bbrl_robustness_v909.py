"""Robustness and sensitivity diagnostics for paired BBRL experiment outputs.

All diagnostics are descriptive/sensitivity analyses. They do not replace the
registered confirmatory analysis or resolve the S3 notation ambiguity.
"""
from __future__ import annotations

from math import isfinite, sqrt
from random import Random
from statistics import mean, median, pstdev
from typing import Mapping, Sequence


def _finite(values: Sequence[float], name: str, minimum: int = 1) -> list[float]:
    out = [float(x) for x in values]
    if len(out) < minimum or not all(isfinite(x) for x in out):
        raise ValueError(f"{name} must contain at least {minimum} finite values")
    return out


def paired_differences(a: Sequence[float], b: Sequence[float]) -> list[float]:
    aa = _finite(a, "a", 2)
    bb = _finite(b, "b", 2)
    if len(aa) != len(bb):
        raise ValueError("paired inputs must have equal length")
    return [x - y for x, y in zip(aa, bb)]


def percentile(sorted_values: Sequence[float], q: float) -> float:
    vals = _finite(sorted_values, "sorted_values")
    if not 0.0 <= q <= 1.0:
        raise ValueError("q must be in [0, 1]")
    vals = sorted(vals)
    pos = (len(vals) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(vals) - 1)
    frac = pos - lo
    return vals[lo] * (1.0 - frac) + vals[hi] * frac


def paired_bootstrap_mean_ci(a: Sequence[float], b: Sequence[float], *, seed: int,
                              resamples: int = 10000, confidence: float = 0.95) -> dict:
    """Percentile bootstrap CI by resampling paired differences with replacement."""
    diffs = paired_differences(a, b)
    if resamples < 100 or not 0.0 < confidence < 1.0:
        raise ValueError("resamples must be >=100 and confidence in (0,1)")
    rng = Random(int(seed))
    n = len(diffs)
    means = [mean(diffs[rng.randrange(n)] for _ in range(n)) for _ in range(resamples)]
    tail = (1.0 - confidence) / 2.0
    return {"n_pairs": n, "mean_difference_a_minus_b": mean(diffs),
            "confidence": confidence, "resamples": resamples, "seed": int(seed),
            "percentile_interval": [percentile(means, tail), percentile(means, 1.0-tail)],
            "method": "PAIRED_PERCENTILE_BOOTSTRAP_SENSITIVITY_ONLY"}


def leave_one_out_means(a: Sequence[float], b: Sequence[float]) -> dict:
    diffs = paired_differences(a, b)
    if len(diffs) < 3:
        raise ValueError("at least three pairs required for leave-one-out analysis")
    full = mean(diffs)
    loo = [(sum(diffs) - x) / (len(diffs) - 1) for x in diffs]
    return {"full_mean_difference": full, "leave_one_out_means": loo,
            "min_leave_one_out_mean": min(loo), "max_leave_one_out_mean": max(loo),
            "max_absolute_shift": max(abs(x-full) for x in loo),
            "sign_stable": all((x >= 0) == (full >= 0) for x in loo),
            "method": "INFLUENCE_DIAGNOSTIC_NOT_EXCLUSION_RULE"}


def mad_outlier_diagnostic(values: Sequence[float], threshold: float = 3.5) -> dict:
    vals = _finite(values, "values", 3)
    if threshold <= 0 or not isfinite(threshold):
        raise ValueError("threshold must be positive and finite")
    med = median(vals)
    mad = median([abs(x-med) for x in vals])
    if mad == 0:
        scores = [0.0 if x == med else float("inf") for x in vals]
    else:
        scores = [0.67448975 * abs(x-med) / mad for x in vals]
    flagged = [i for i, score in enumerate(scores) if score > threshold]
    return {"median": med, "mad": mad, "threshold": threshold,
            "modified_z_scores": scores, "flagged_indices_zero_based": flagged,
            "policy": "FLAG_ONLY_NEVER_AUTOMATICALLY_DELETE"}


def runtime_stability(seconds: Sequence[float]) -> dict:
    vals = _finite(seconds, "seconds", 2)
    if any(x <= 0 for x in vals):
        raise ValueError("runtime values must be positive")
    mu = mean(vals)
    sd = pstdev(vals)
    return {"n": len(vals), "mean_seconds": mu, "median_seconds": median(vals),
            "population_sd_seconds": sd, "coefficient_of_variation": sd/mu,
            "min_seconds": min(vals), "max_seconds": max(vals),
            "interpretation": "DESCRIPTIVE_RUNTIME_STABILITY_ONLY"}


def resource_summary(records: Sequence[Mapping[str, float]]) -> dict:
    if not records:
        raise ValueError("at least one resource record required")
    wall = _finite([r["wall_seconds"] for r in records], "wall_seconds")
    cpu = _finite([r["cpu_seconds"] for r in records], "cpu_seconds")
    rss = _finite([r["sampled_peak_rss_bytes"] for r in records], "sampled_peak_rss_bytes")
    if any(x <= 0 for x in wall + cpu + rss):
        raise ValueError("resource measurements must be positive")
    return {"n_records": len(records), "wall_seconds_median": median(wall),
            "cpu_seconds_median": median(cpu), "sampled_peak_rss_bytes_median": median(rss),
            "rss_semantics": "SAMPLED_PROCESS_TREE_ESTIMATE_NOT_OS_EXACT_HIGH_WATER_MARK",
            "comparability_warning": "RESOURCE_METRICS_DO_NOT_DEFINE_ALGORITHM_INDEPENDENT_WORK"}


def strict_complete_pairs(a: Sequence[float | None], b: Sequence[float | None]) -> dict:
    if len(a) != len(b):
        raise ValueError("paired inputs must have equal length")
    missing = [i for i, (x, y) in enumerate(zip(a, b)) if x is None or y is None]
    if missing:
        return {"admitted": False, "missing_pair_indices_zero_based": missing,
                "policy": "COMPLETE_CASE_PAIR_REQUIRED_NO_IMPUTATION"}
    diffs = paired_differences([float(x) for x in a], [float(y) for y in b])
    return {"admitted": True, "n_pairs": len(diffs), "missing_pair_indices_zero_based": [],
            "mean_difference": mean(diffs), "policy": "COMPLETE_CASE_PAIR_REQUIRED_NO_IMPUTATION"}


def sensitivity_grid(observed: Mapping[str, Sequence[float]], *, seed: int = 909) -> dict:
    """Run deterministic bootstrap and influence diagnostics for named contrasts."""
    if not observed:
        raise ValueError("at least one named contrast required")
    out = {}
    for name, differences in observed.items():
        vals = _finite(differences, f"{name}", 3)
        zeros = [0.0] * len(vals)
        out[name] = {
            "bootstrap_mean_ci": paired_bootstrap_mean_ci(vals, zeros, seed=seed),
            "leave_one_out": leave_one_out_means(vals, zeros),
            "outlier_diagnostic": mad_outlier_diagnostic(vals),
        }
    return {"contrasts": out, "seed": seed,
            "status": "DESCRIPTIVE_SENSITIVITY_ONLY_NOT_CONFIRMATORY_INFERENCE"}
