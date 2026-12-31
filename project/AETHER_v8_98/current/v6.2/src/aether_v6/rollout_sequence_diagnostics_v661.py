"""Descriptive dependence and drift diagnostics for ordered UCT rollout returns.

These diagnostics do not turn an adaptive persistent-UCT sequence into an IID
Gaussian observation model. HAC and batch-means quantities are sensitivity
descriptors whose usual inferential guarantees require stability assumptions
that must be assessed separately.
"""
from __future__ import annotations

import numpy as np


def _finite_sequence(values) -> np.ndarray:
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or x.size < 8:
        raise ValueError("values must be a one-dimensional sequence with at least 8 observations")
    if not np.all(np.isfinite(x)):
        raise ValueError("values must contain only finite observations")
    return x


def _autocorrelation(x: np.ndarray, max_lag: int) -> list[float]:
    centered = x - x.mean()
    denom = float(centered @ centered)
    if denom <= np.finfo(float).eps:
        return [0.0 for _ in range(max_lag)]
    return [float(centered[:-lag] @ centered[lag:] / denom)
            for lag in range(1, max_lag + 1)]


def _newey_west_mean_se(x: np.ndarray, max_lag: int) -> float:
    """Bartlett/Newey-West standard error for the sample mean."""
    n = x.size
    centered = x - x.mean()
    gamma0 = float(centered @ centered / n)
    long_run = gamma0
    for lag in range(1, max_lag + 1):
        gamma = float(centered[lag:] @ centered[:-lag] / n)
        weight = 1.0 - lag / (max_lag + 1.0)
        long_run += 2.0 * weight * gamma
    # Negative estimates can occur in finite samples; zero is the conservative
    # numerical floor for a variance estimate, not evidence of independence.
    return float(np.sqrt(max(long_run, 0.0) / n))


def diagnose_rollout_sequence(values, q_star: float, *, batch_size: int = 50,
                              max_lag: int = 20) -> dict:
    """Summarize ordered rollout returns against exact Q* without IID claims.

    Parameters
    ----------
    values:
        Raw returns in their actual sampling order from one persistent sampler.
    q_star:
        Exact dynamic-programming Q* for the same state-action.
    batch_size:
        Number of consecutive observations per non-overlapping batch.
    max_lag:
        Maximum lag for sample autocorrelation and Newey-West sensitivity SE.

    Returns
    -------
    dict
        Descriptive estimates only. The output always marks calibration as
        unresolved because finite-sample persistent UCT returns are adaptive,
        and their expectation may reflect a suboptimal evolving UCT/rollout
        policy rather than Q* itself.
    """
    x = _finite_sequence(values)
    q = float(q_star)
    if not np.isfinite(q):
        raise ValueError("q_star must be finite")
    if not isinstance(batch_size, (int, np.integer)) or isinstance(batch_size, bool) or batch_size < 2:
        raise ValueError("batch_size must be an integer >= 2")
    if not isinstance(max_lag, (int, np.integer)) or isinstance(max_lag, bool):
        raise ValueError("max_lag must be an integer")
    if max_lag < 0 or max_lag >= x.size:
        raise ValueError("max_lag must lie in [0, n-1]")

    n = int(x.size)
    mean = float(x.mean())
    variance = float(x.var(ddof=1))
    iid_se = float(np.sqrt(variance / n))
    hac_se = _newey_west_mean_se(x, int(max_lag)) if max_lag else iid_se
    acf = _autocorrelation(x, int(max_lag))

    complete = n // int(batch_size)
    if complete >= 2:
        used = x[:complete * int(batch_size)].reshape(complete, int(batch_size))
        batch_means = used.mean(axis=1)
        batch_se = float(batch_means.std(ddof=1) / np.sqrt(complete))
        batch_values = batch_means.tolist()
    else:
        batch_se = None
        batch_values = []

    half = n // 2
    first_mean = float(x[:half].mean())
    second_mean = float(x[half:].mean())
    split_diff = second_mean - first_mean
    split_ratio = (float(abs(split_diff) / iid_se) if iid_se > 0 else
                   (0.0 if split_diff == 0 else float("inf")))
    t = np.arange(n, dtype=float)
    slope = float(np.polyfit(t, x, 1)[0])
    hac_ratio = float(hac_se / iid_se) if iid_se > 0 else (1.0 if hac_se == 0 else float("inf"))

    return {
        "n": n,
        "q_star": q,
        "sample_mean": mean,
        "sample_variance": variance,
        "deviation_from_q_star": float(mean - q),
        "mean_squared_error_vs_q_star": float(np.mean((x - q) ** 2)),
        "naive_iid_se_descriptive_only": iid_se,
        "newey_west_mean_se_sensitivity_only": hac_se,
        "newey_west_lag": int(max_lag),
        "hac_to_iid_se_ratio": hac_ratio,
        "autocorrelation": {str(i + 1): value for i, value in enumerate(acf)},
        "batch_size": int(batch_size),
        "complete_batches": complete,
        "batch_means": batch_values,
        "batch_means_se_sensitivity_only": batch_se,
        "first_half_mean": first_mean,
        "second_half_mean": second_mean,
        "second_minus_first_half_mean": float(split_diff),
        "split_half_difference_in_naive_iid_se": split_ratio,
        "linear_time_slope_per_observation": slope,
        "calibration_status": "UNRESOLVED_ADAPTIVE_SEQUENCE",
        "interpretation": (
            "Descriptive diagnostics only. Persistent UCT changes its sampling policy as the tree grows. "
            "A deviation from Q* conflates finite-policy/rollout approximation with Monte Carlo error; "
            "HAC and batch-means SEs do not establish stationarity, Gaussianity, or a calibrated likelihood."
        ),
    }
