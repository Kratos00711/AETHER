import pytest
from aether_v6.bbrl_robustness_v909 import (
    paired_differences, percentile, paired_bootstrap_mean_ci, leave_one_out_means,
    mad_outlier_diagnostic, runtime_stability, resource_summary,
    strict_complete_pairs, sensitivity_grid,
)


def test_paired_differences_order():
    assert paired_differences([3, 5], [1, 2]) == [2, 3]


def test_paired_length_mismatch_rejected():
    with pytest.raises(ValueError): paired_differences([1, 2], [1])


def test_nonfinite_rejected():
    with pytest.raises(ValueError): paired_differences([1, float('nan')], [0, 0])


def test_percentile_interpolates():
    assert percentile([0, 10], .25) == 2.5


def test_percentile_rejects_invalid_q():
    with pytest.raises(ValueError): percentile([1, 2], 1.1)


def test_bootstrap_is_seed_deterministic():
    a = paired_bootstrap_mean_ci([2, 3, 5, 7], [0]*4, seed=9, resamples=500)
    b = paired_bootstrap_mean_ci([2, 3, 5, 7], [0]*4, seed=9, resamples=500)
    assert a == b


def test_bootstrap_labels_sensitivity_only():
    r = paired_bootstrap_mean_ci([2, 3, 5], [0]*3, seed=1, resamples=100)
    assert 'SENSITIVITY_ONLY' in r['method']


def test_bootstrap_rejects_too_few_resamples():
    with pytest.raises(ValueError): paired_bootstrap_mean_ci([1, 2], [0, 0], seed=1, resamples=10)


def test_leave_one_out_sign_stable():
    r = leave_one_out_means([3, 4, 5], [0, 0, 0])
    assert r['sign_stable'] is True


def test_leave_one_out_influence_detected():
    r = leave_one_out_means([100, 1, 1], [0, 0, 0])
    assert r['max_absolute_shift'] > 1


def test_leave_one_out_requires_three():
    with pytest.raises(ValueError): leave_one_out_means([1, 2], [0, 0])


def test_mad_flags_extreme_but_never_deletes():
    r = mad_outlier_diagnostic([1, 1, 1, 1, 20])
    assert r['flagged_indices_zero_based'] == [4]
    assert 'NEVER_AUTOMATICALLY_DELETE' in r['policy']


def test_runtime_stability_cv():
    r = runtime_stability([2, 2, 2])
    assert r['coefficient_of_variation'] == 0


def test_runtime_rejects_zero():
    with pytest.raises(ValueError): runtime_stability([1, 0])


def test_resource_summary_discloses_rss_semantics():
    r = resource_summary([{'wall_seconds': 2, 'cpu_seconds': 1, 'sampled_peak_rss_bytes': 100}])
    assert 'NOT_OS_EXACT' in r['rss_semantics']


def test_missing_pairs_fail_closed():
    r = strict_complete_pairs([1, None], [0, 0])
    assert r['admitted'] is False and r['missing_pair_indices_zero_based'] == [1]


def test_complete_pairs_admitted():
    assert strict_complete_pairs([1, 2], [0, 1])['admitted'] is True


def test_sensitivity_grid_is_not_confirmatory():
    r = sensitivity_grid({'gc': [2, 3, 4]}, seed=909)
    assert 'NOT_CONFIRMATORY' in r['status']


def test_sensitivity_grid_rejects_empty():
    with pytest.raises(ValueError): sensitivity_grid({})
