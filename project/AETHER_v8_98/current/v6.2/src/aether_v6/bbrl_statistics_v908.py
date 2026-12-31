"""Transparent paired-return statistics for BBRL reproduction.

This module deliberately does not claim exact reproduction of S3's paired Z test:
its printed dispersion expression and subsequent sigma notation are ambiguous.
"""
from __future__ import annotations

from math import erf, erfc, isfinite, sqrt
from statistics import mean, variance
from typing import Iterable, Sequence


def discounted_return(rewards: Iterable[float], gamma: float) -> float:
    if not isfinite(gamma) or not 0.0 <= gamma <= 1.0:
        raise ValueError("gamma must be finite and in [0, 1]")
    total = 0.0
    factor = 1.0
    count = 0
    for reward in rewards:
        value = float(reward)
        if not isfinite(value):
            raise ValueError("rewards must be finite")
        total += factor * value
        factor *= gamma
        count += 1
    if count == 0:
        raise ValueError("at least one reward is required")
    return total


def _paired_differences(scores_a: Sequence[float], scores_b: Sequence[float]) -> list[float]:
    if len(scores_a) != len(scores_b):
        raise ValueError("paired score vectors must have equal length")
    if len(scores_a) < 2:
        raise ValueError("at least two paired observations are required")
    a = [float(x) for x in scores_a]
    b = [float(x) for x in scores_b]
    if not all(isfinite(x) for x in a + b):
        raise ValueError("scores must be finite")
    return [x - y for x, y in zip(a, b)]


def paired_return_summary(scores_a: Sequence[float], scores_b: Sequence[float]) -> dict:
    """Summarize paired A-B differences without selecting a significance claim."""
    diffs = _paired_differences(scores_a, scores_b)
    n = len(diffs)
    md = mean(diffs)
    sd = sqrt(variance(diffs))
    se = sd / sqrt(n)
    return {
        "n_pairs": n,
        "mean_difference_a_minus_b": md,
        "sample_sd_difference": sd,
        "standard_error": se,
        "paper_approx_95_interval_factor2": [md - 2.0 * se, md + 2.0 * se],
        "normal_95_interval_factor1_96": [md - 1.96 * se, md + 1.96 * se],
        "s3_exact_reproduction_status": "NOT_CLAIMED_DISPERSION_NOTATION_AMBIGUOUS",
    }


def paired_normal_sensitivity(scores_a: Sequence[float], scores_b: Sequence[float], alternative: str = "greater") -> dict:
    """Asymptotic paired-normal sensitivity analysis using sample SD.

    This is a transparent conventional calculation, not a silent resolution of S3.
    """
    summary = paired_return_summary(scores_a, scores_b)
    se = summary["standard_error"]
    if se == 0.0:
        z = 0.0 if summary["mean_difference_a_minus_b"] == 0.0 else (float("inf") if summary["mean_difference_a_minus_b"] > 0 else -float("inf"))
    else:
        z = summary["mean_difference_a_minus_b"] / se
    cdf = lambda x: 0.5 * (1.0 + erf(x / sqrt(2.0)))
    if alternative == "greater":
        p = 0.0 if z == float("inf") else (1.0 if z == -float("inf") else 1.0 - cdf(z))
    elif alternative == "less":
        p = 0.0 if z == -float("inf") else (1.0 if z == float("inf") else cdf(z))
    elif alternative == "two-sided":
        p = 0.0 if abs(z) == float("inf") else erfc(abs(z) / sqrt(2.0))
    else:
        raise ValueError("alternative must be greater, less, or two-sided")
    return {**summary, "z_sample_sd_sensitivity": z, "p_value_unadjusted": p,
            "alternative": alternative,
            "interpretation": "SENSITIVITY_ONLY_NOT_CANONICAL_S3_REPRODUCTION"}


def holm_adjust(p_values: Sequence[float]) -> list[float]:
    """Holm step-down adjusted p-values, returned in original order."""
    p = [float(x) for x in p_values]
    if not p or any(not isfinite(x) or x < 0.0 or x > 1.0 for x in p):
        raise ValueError("p_values must be a non-empty sequence of finite values in [0, 1]")
    m = len(p)
    order = sorted(range(m), key=lambda i: p[i])
    adjusted = [0.0] * m
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p[idx]))
        adjusted[idx] = running
    return adjusted
