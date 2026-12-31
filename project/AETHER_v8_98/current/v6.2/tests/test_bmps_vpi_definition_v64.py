import numpy as np
from aether_v6.bmps import bmps_multi_features


def test_uniform_two_arm_vpi_matches_closed_form():
    # For two independent U(0,1) arms: E[max]=2/3 and max(E[theta])=1/2.
    _, vpi, _ = bmps_multi_features([1., 1.], [1., 1.], .01,
                                    mc_samples=400_000, seed=123)
    assert abs(vpi - 1/6) < .002


def test_vpi_is_expected_max_minus_max_mean_not_clipped_positive_part():
    # This seed/sample makes the distinction material; direct reference uses
    # the exact same posterior draws to isolate the formula from MC noise.
    from numpy.random import default_rng
    a = np.array([1., 1.]); b = np.array([1., 1.]); n = 100_000; seed = 19
    draws = default_rng(seed).beta(a, b, size=(n, 2))
    expected = float(draws.max(axis=1).mean() - .5)
    wrong_positive_part = float(np.maximum(draws.max(axis=1) - .5, 0).mean())
    _, actual, _ = bmps_multi_features(a, b, .01, mc_samples=n, seed=seed)
    assert abs(actual - expected) < 1e-12
    assert wrong_positive_part > actual + .03


def test_bmps_features_match_uniform_beta_closed_forms_for_k2_to_k5():
    # Independent Uniform(0,1) posterior arms: E[max theta]=k/(k+1),
    # current best mean=1/2; VPI_sub_i=E[max(theta_i,1/2)]-1/2=1/8.
    for k in range(2, 6):
        voi, vpi, vpi_sub = bmps_multi_features([1.]*k, [1.]*k, .01,
                                                mc_samples=250_000, seed=500+k)
        assert np.allclose(voi, 1/12, atol=1e-12)
        assert abs(vpi - (k/(k+1)-.5)) < .003
        assert np.allclose(vpi_sub, 1/8, atol=.003)
