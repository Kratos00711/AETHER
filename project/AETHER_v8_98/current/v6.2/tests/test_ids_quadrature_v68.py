import numpy as np
import pytest
from aether_v6.bandit_baselines import ids_statistics
from aether_v6.ids_quadrature import beta_bernoulli_ids_reference


def test_uniform_closed_form_features_k2_to_k5():
    for k in range(2, 6):
        d, info, vinfo, pstar = beta_bernoulli_ids_reference(np.ones(k), np.ones(k))
        assert np.allclose(pstar, 1 / k, atol=2e-8)
        assert np.allclose(d, k / (k + 1) - 0.5, atol=2e-8)
        assert np.allclose(vinfo, vinfo[0], atol=2e-8)
        assert np.allclose(info, info[0], atol=2e-8)
        if k == 2:
            assert np.allclose(vinfo, 1 / 36, atol=2e-8)


def test_reference_matches_independent_monte_carlo_across_posterior_shapes():
    states = [
        ([0.5, 2.0, 3.0], [0.7, 1.5, 4.0]),       # skewed / diffuse
        ([20.0, 21.0, 19.0], [20.0, 20.0, 21.0]), # concentrated near tie
        ([8.0, 2.0, 3.0, 5.0], [2.0, 8.0, 4.0, 3.0]), # dominant arm
        ([0.3, 0.7], [0.4, 0.6]),                  # highly skewed two-arm
    ]
    for idx, (a, b) in enumerate(states):
        ref = beta_bernoulli_ids_reference(a, b)
        mc = ids_statistics(a, b, n_samples=300_000, seed=9100 + idx)
        for got, expected in zip(mc, ref):
            assert np.max(np.abs(got - expected)) < 0.009


def test_reference_rejects_invalid_posteriors():
    for a, b in [([], []), ([1, 2], [1]), ([0, 1], [1, 1]), ([np.nan], [1]), ([1], [np.inf])]:
        with pytest.raises(ValueError):
            beta_bernoulli_ids_reference(a, b)


def test_quadrature_rejects_unresolved_extreme_shape_integrals():
    # QUADPACK previously emitted IntegrationWarning but still returned finite
    # values. Such values must not be accepted as a calibrated reference.
    with pytest.raises(ArithmeticError, match="did not certify"):
        beta_bernoulli_ids_reference([0.05, 0.08], [0.07, 0.06])


def test_quadrature_and_mc_extend_to_eight_arms():
    a = np.array([0.8, 1.1, 1.4, 1.7, 2.0, 2.3, 2.6, 2.9])
    b = np.array([2.9, 2.6, 2.3, 2.0, 1.7, 1.4, 1.1, 0.8])
    ref = beta_bernoulli_ids_reference(a, b)
    assert np.isclose(np.sum(ref[3]), 1.0, atol=2e-8)
    mc = ids_statistics(a, b, n_samples=200_000, seed=69008)
    for got, expected in zip(mc, ref):
        assert np.max(np.abs(got - expected)) < 0.006
