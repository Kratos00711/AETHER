import numpy as np
import pytest
from aether_v6.gaussian_posterior import GaussianPosterior


def test_scalar_normal_normal_update_matches_closed_form():
    p = GaussianPosterior(np.array([1.2]), np.array([[2.0]]))
    post = p.observe([1.0], 2.5, 0.5)
    expected_var = 2.0 * 0.5 / 2.5
    expected_mean = (0.5 * 1.2 + 2.0 * 2.5) / 2.5
    assert post.mean[0] == pytest.approx(expected_mean)
    assert post.covariance[0, 0] == pytest.approx(expected_var)


def test_correlated_update_matches_precision_form():
    mu = np.array([0.2, -0.4, 0.7])
    cov = np.array([[1.4, 0.3, 0.1], [0.3, 0.9, -0.2], [0.1, -0.2, 0.8]])
    h = np.array([0.0, 1.0, 0.0]); y = 1.1; r = 0.25
    prior = GaussianPosterior(mu, cov)
    got = prior.observe(h, y, r)
    precision = np.linalg.inv(cov) + np.outer(h, h) / r
    cov_ref = np.linalg.inv(precision)
    mean_ref = cov_ref @ (np.linalg.solve(cov, mu) + h * y / r)
    assert np.allclose(got.mean, mean_ref, atol=1e-12)
    assert np.allclose(got.covariance, cov_ref, atol=1e-12)


def test_predictive_variance_and_sampling_reproducible():
    p = GaussianPosterior(np.array([0.0, 1.0]), np.array([[1.0, .4], [.4, 2.0]]))
    mean, var = p.predictive([1.0, -1.0], .5)
    assert mean == pytest.approx(-1.0)
    assert var == pytest.approx(2.7)
    a = p.sample_observation([1, 0], .5, np.random.default_rng(12))
    b = p.sample_observation([1, 0], .5, np.random.default_rng(12))
    assert a == b


def test_update_preserves_psd_and_reduces_uncertainty():
    p = GaussianPosterior(np.zeros(2), np.array([[1.0, .6], [.6, 1.5]]))
    q = p.observe([1, 0], .3, .2)
    assert np.linalg.eigvalsh(q.covariance).min() >= -1e-12
    assert np.trace(q.covariance) < np.trace(p.covariance)
    assert q.covariance[1, 1] < p.covariance[1, 1]


@pytest.mark.parametrize("mean,cov", [([np.nan], [[1]]), ([1], [[-1]]), ([1, 2], [[1]])])
def test_invalid_posterior_rejected(mean, cov):
    with pytest.raises(ValueError):
        GaussianPosterior(np.array(mean), np.array(cov))


def test_invalid_observation_inputs_rejected():
    p = GaussianPosterior(np.zeros(2), np.eye(2))
    for h, y, r in [([0, 0], 1, 1), ([1], 1, 1), ([1, 0], np.nan, 1), ([1, 0], 1, 0)]:
        with pytest.raises(ValueError):
            p.observe(h, y, r)
