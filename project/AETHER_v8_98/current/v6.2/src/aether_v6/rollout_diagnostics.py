"""Dependence and drift diagnostics for adaptive UCT rollout observations.

These diagnostics do not make adaptive observations IID or Gaussian. They
quantify departures from the IID approximation and provide a batch-means
uncertainty estimate when enough approximately stationary batches exist.
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np
from scipy.stats import t as student_t, skew, kurtosis


@dataclass(frozen=True)
class RolloutSequenceDiagnostics:
    samples: int
    mean: float
    variance: float
    skewness: float
    excess_kurtosis: float
    naive_iid_standard_error: float
    batch_means_standard_error: float
    effective_sample_size: float
    lag1_autocorrelation: float
    max_abs_autocorrelation: float
    first_batch_mean: float
    last_batch_mean: float
    first_last_drift: float
    linear_trend_per_sample: float
    batch_means: tuple[float, ...]
    autocorrelations: tuple[float, ...]
    confidence_interval_95: tuple[float, float]


def _autocorrelation(x: np.ndarray, max_lag: int) -> np.ndarray:
    centered = x - x.mean()
    denom = float(centered @ centered)
    if denom <= np.finfo(float).eps:
        return np.zeros(max_lag + 1, dtype=float)
    out = np.empty(max_lag + 1, dtype=float)
    out[0] = 1.0
    for lag in range(1, max_lag + 1):
        out[lag] = float(centered[:-lag] @ centered[lag:] / denom)
    return out


def _initial_positive_sequence_ess(acf: np.ndarray, n: int) -> float:
    """Conservative Geyer paired-positive-sequence ESS approximation."""
    total = 0.0
    lag = 1
    while lag + 1 < len(acf):
        pair = float(acf[lag] + acf[lag + 1])
        if not np.isfinite(pair) or pair <= 0:
            break
        total += pair
        lag += 2
    tau = max(1.0, 1.0 + 2.0 * total)
    return float(min(n, max(1.0, n / tau)))


def diagnose_rollout_sequence(values, *, batches: int = 8,
                              max_lag: int = 40) -> RolloutSequenceDiagnostics:
    """Summarize dependence, drift, and batch-means uncertainty.

    The sequence must be long enough to form at least four batches with at
    least eight observations each. The t interval is descriptive and only has
    nominal coverage if batch means are approximately independent/stationary.
    """
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or x.size < 32 or not np.all(np.isfinite(x)):
        raise ValueError("values must be a finite 1D array with at least 32 samples")
    if not isinstance(batches, int) or isinstance(batches, bool) or batches < 4 or batches > x.size // 8:
        raise ValueError("batches must provide at least 8 observations per batch and be >= 4")
    if not isinstance(max_lag, int) or isinstance(max_lag, bool) or max_lag < 1:
        raise ValueError("max_lag must be a positive integer")

    n = int(x.size)
    usable = (n // batches) * batches
    block = x[:usable].reshape(batches, usable // batches)
    means = block.mean(axis=1)
    var = float(x.var(ddof=1))
    naive_se = float(np.sqrt(var / n))
    batch_se = float(means.std(ddof=1) / np.sqrt(batches))
    acf = _autocorrelation(x, min(max_lag, n - 1))
    ess = _initial_positive_sequence_ess(acf, n)
    first, last = float(means[0]), float(means[-1])
    drift_scale = float(np.sqrt(max(var, 0.0)))
    drift = (last - first) / drift_scale if drift_scale > 0 else 0.0
    idx = np.arange(n, dtype=float)
    slope = float(np.polyfit(idx, x, 1)[0])
    half = float(student_t.ppf(0.975, df=batches - 1) * batch_se)
    mean = float(x.mean())
    return RolloutSequenceDiagnostics(
        samples=n, mean=mean, variance=var,
        skewness=float(skew(x, bias=False)),
        excess_kurtosis=float(kurtosis(x, fisher=True, bias=False)),
        naive_iid_standard_error=naive_se,
        batch_means_standard_error=batch_se,
        effective_sample_size=ess,
        lag1_autocorrelation=float(acf[1]),
        max_abs_autocorrelation=float(np.max(np.abs(acf[1:]))),
        first_batch_mean=first, last_batch_mean=last,
        first_last_drift=float(drift), linear_trend_per_sample=slope,
        batch_means=tuple(float(v) for v in means),
        autocorrelations=tuple(float(v) for v in acf[1:]),
        confidence_interval_95=(mean - half, mean + half),
    )
