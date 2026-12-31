import numpy as np
import pytest
from aether_v6.ids_quadrature import beta_bernoulli_ids_reference
from aether_v6.ids_high_precision_reference import beta_bernoulli_ids_high_precision


@pytest.mark.parametrize("a,b", [
    ([1, 1], [1, 1]),
    ([2, 3, 4], [3, 2, 5]),
    ([0.5, 0.7], [0.8, 0.6]),
    ([1.2, 2.4, 3.1, 1.8], [2.1, 1.1, 2.7, 3.3]),
])
def test_high_precision_reference_matches_scipy_logit_reference(a, b):
    hp = beta_bernoulli_ids_high_precision(a, b, dps=40)
    scipy_ref = beta_bernoulli_ids_reference(a, b)
    for got, expected in zip(hp, scipy_ref):
        assert np.max(np.abs(got - expected)) < 2e-7


def test_high_precision_uniform_two_arm_closed_form():
    delta, info, vinfo, pstar = beta_bernoulli_ids_high_precision([1, 1], [1, 1])
    assert np.allclose(pstar, [0.5, 0.5], atol=1e-12)
    assert np.allclose(delta, [1/6, 1/6], atol=1e-12)
    assert np.allclose(vinfo, [1/36, 1/36], atol=1e-12)
    assert np.allclose(info, [(2/3)*np.log(4/3)+(1/3)*np.log(2/3), (2/3)*np.log(4/3)+(1/3)*np.log(2/3)], atol=1e-12)


def test_high_precision_reference_rejects_nonpositive_shapes():
    with pytest.raises(ValueError, match="Beta shapes >= 0.5"):
        beta_bernoulli_ids_high_precision([0.0, 0.08], [0.07, 0.06])
    with pytest.raises(ValueError, match="2--5 arms"):
        beta_bernoulli_ids_high_precision([1], [1])


def test_high_precision_reference_enforces_documented_half_shape_boundary():
    # Exactly 0.5 is inside the audited envelope; just below it is not.
    result = beta_bernoulli_ids_high_precision([0.5, 0.7], [0.8, 0.6], dps=30)
    assert abs(float(np.sum(result[3])) - 1.0) < 1e-12
    with pytest.raises(ValueError, match="Beta shapes >= 0.5"):
        beta_bernoulli_ids_high_precision([0.499999, 0.7], [0.8, 0.6], dps=30)


def test_high_precision_extreme_endpoint_case_is_rejected_at_domain_boundary():
    with pytest.raises(ValueError, match="Beta shapes >= 0.5"):
        beta_bernoulli_ids_high_precision([0.05, 0.08], [0.07, 0.06], dps=25)
