import math
import pytest
from aether_v6.bbrl_statistics_v908 import (
    discounted_return, paired_return_summary, paired_normal_sensitivity, holm_adjust,
)


def test_discounted_return_gamma_one():
    assert discounted_return([1, 2, 3], 1.0) == 6.0


def test_discounted_return_discounting():
    assert discounted_return([1, 1, 1], 0.5) == pytest.approx(1.75)


def test_discounted_return_rejects_empty():
    with pytest.raises(ValueError): discounted_return([], 0.95)


def test_discounted_return_rejects_invalid_gamma():
    with pytest.raises(ValueError): discounted_return([1], 1.1)


def test_discounted_return_rejects_nan():
    with pytest.raises(ValueError): discounted_return([float('nan')], 0.95)


def test_paired_summary_known_differences():
    x = paired_return_summary([3, 5, 7], [1, 2, 3])
    assert x['n_pairs'] == 3
    assert x['mean_difference_a_minus_b'] == pytest.approx(3.0)
    assert x['sample_sd_difference'] == pytest.approx(1.0)
    assert x['standard_error'] == pytest.approx(1 / math.sqrt(3))


def test_paired_summary_uses_paper_factor_two_interval():
    x = paired_return_summary([2, 4, 6], [1, 2, 3])
    lo, hi = x['paper_approx_95_interval_factor2']
    assert lo == pytest.approx(2 - 2 / math.sqrt(3))
    assert hi == pytest.approx(2 + 2 / math.sqrt(3))


def test_paired_summary_rejects_unequal_lengths():
    with pytest.raises(ValueError): paired_return_summary([1, 2], [1])


def test_paired_summary_rejects_single_pair():
    with pytest.raises(ValueError): paired_return_summary([1], [0])


def test_paired_summary_rejects_nonfinite():
    with pytest.raises(ValueError): paired_return_summary([1, float('inf')], [0, 0])


def test_normal_sensitivity_greater():
    x = paired_normal_sensitivity([4, 5, 6, 7], [1, 2, 3, 4], 'greater')
    assert x['z_sample_sd_sensitivity'] > 0
    assert x['p_value_unadjusted'] < 0.5
    assert 'SENSITIVITY_ONLY' in x['interpretation']


def test_normal_sensitivity_two_sided():
    x = paired_normal_sensitivity([4, 5, 6], [1, 2, 3], 'two-sided')
    assert 0 <= x['p_value_unadjusted'] <= 1


def test_normal_sensitivity_rejects_bad_alternative():
    with pytest.raises(ValueError): paired_normal_sensitivity([2, 3], [1, 1], 'up')


def test_holm_adjust_known_order():
    assert holm_adjust([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


def test_holm_adjust_preserves_input_order():
    out = holm_adjust([0.04, 0.01])
    assert out == pytest.approx([0.04, 0.02])


def test_holm_adjust_rejects_invalid_values():
    with pytest.raises(ValueError): holm_adjust([0.1, 1.2])


def test_s3_ambiguity_is_explicit():
    x = paired_return_summary([2, 3], [1, 1])
    assert x['s3_exact_reproduction_status'] == 'NOT_CLAIMED_DISPERSION_NOTATION_AMBIGUOUS'
