import numpy as np
import pytest
from aether_v6.rollout_diagnostics import diagnose_rollout_sequence


def test_iid_sequence_has_near_nominal_ess_and_small_lag_one():
    x = np.random.default_rng(123).normal(size=8192)
    d = diagnose_rollout_sequence(x, batches=16, max_lag=30)
    assert d.samples == 8192
    assert d.effective_sample_size > 0.75 * d.samples
    assert abs(d.lag1_autocorrelation) < 0.06
    assert d.batch_means_standard_error > 0
    assert d.confidence_interval_95[0] < d.mean < d.confidence_interval_95[1]


def test_ar1_sequence_reduces_effective_sample_size():
    rng = np.random.default_rng(321)
    eps = rng.normal(size=8192)
    x = np.zeros_like(eps)
    for i in range(1, x.size):
        x[i] = 0.85 * x[i - 1] + eps[i]
    d = diagnose_rollout_sequence(x, batches=16, max_lag=100)
    assert d.lag1_autocorrelation > 0.75
    assert d.effective_sample_size < 0.35 * d.samples
    assert d.batch_means_standard_error > d.naive_iid_standard_error


def test_trend_is_visible_in_batch_drift():
    x = np.random.default_rng(9).normal(size=4096) + np.linspace(0, 2, 4096)
    d = diagnose_rollout_sequence(x, batches=8, max_lag=20)
    assert d.last_batch_mean > d.first_batch_mean
    assert d.first_last_drift > 1.0


def test_rejects_invalid_sequences_and_batch_settings():
    with pytest.raises(ValueError):
        diagnose_rollout_sequence([1.0] * 20)
    with pytest.raises(ValueError):
        diagnose_rollout_sequence(np.arange(64.0), batches=2)
    with pytest.raises(ValueError):
        diagnose_rollout_sequence(np.r_[np.arange(63.0), np.nan])
