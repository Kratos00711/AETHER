"""Source-aligned BMPS formula and Monte-Carlo checks (development tests)."""
import numpy as np
from scipy.integrate import quad
from scipy.stats import beta as beta_dist

from aether_v6.bmps import (
    bmps_multi_features,
    bmps_multi_feature_diagnostics,
    bmps_multi_voc,
)
from aether_v6.bmps_protocol import _weights_from_unit


def _exact_two_arm_vpi(a1, b1, a2, b2):
    """Deterministic quadrature for E[max(theta1,theta2)] - max(E theta)."""
    m1 = a1 / (a1 + b1)
    m2 = a2 / (a2 + b2)

    def expected_max_given_x(x):
        # E[max(x,Y)] = x F_Y(x) + E[Y 1(Y>x)].
        cdf = beta_dist.cdf(x, a2, b2)
        tail_first_moment = m2 * beta_dist.sf(x, a2 + 1, b2)
        return x * cdf + tail_first_moment

    value = quad(
        lambda x: expected_max_given_x(x) * beta_dist.pdf(x, a1, b1),
        0.0, 1.0, epsabs=2e-11, epsrel=2e-11, limit=300,
    )[0]
    return value - max(m1, m2)


def _exact_vpi_sub(a_i, b_i, other_best, current_best):
    value = quad(
        lambda x: max(x, other_best) * beta_dist.pdf(x, a_i, b_i),
        0.0, 1.0, epsabs=2e-11, epsrel=2e-11, limit=300,
    )[0]
    return value - current_best


def test_multi_vpi_and_vpi_sub_match_independent_quadrature_within_mc_error():
    alpha = np.array([2.0, 5.0])
    beta = np.array([3.0, 2.0])
    exact_vpi = _exact_two_arm_vpi(alpha[0], beta[0], alpha[1], beta[1])
    means = alpha / (alpha + beta)
    base = float(means.max())
    exact_sub = np.array([
        _exact_vpi_sub(alpha[i], beta[i], means[1 - i], base)
        for i in range(2)
    ])

    diag = bmps_multi_feature_diagnostics(
        alpha, beta, cost=0.01, mc_samples=250_000, seed=6501
    )
    assert abs(diag["vpi"] - exact_vpi) <= 4.5 * diag["vpi_se"] + 2e-4
    for i in range(2):
        assert abs(diag["vpi_sub"][i] - exact_sub[i]) <= 4.5 * diag["vpi_sub_se"][i] + 2e-4


def test_one_hot_relevance_mapping_and_voc_vector_shape():
    alpha = np.array([1.0, 4.0, 2.0])
    beta = np.array([1.0, 2.0, 5.0])
    voi, vpi, vpi_sub = bmps_multi_features(
        alpha, beta, cost=0.02, mc_samples=180_000, seed=6502
    )
    means = alpha / (alpha + beta)
    base = float(means.max())
    exact_sub = np.array([
        _exact_vpi_sub(alpha[i], beta[i], float(np.max(np.delete(means, i))), base)
        for i in range(3)
    ])
    # VPI_sub(c_i) reveals only theta_i; every other arm remains at its mean.
    diag = bmps_multi_feature_diagnostics(
        alpha, beta, cost=0.02, mc_samples=180_000, seed=6502
    )
    assert voi.shape == (3,)
    assert vpi_sub.shape == (3,)
    assert np.allclose(vpi_sub, diag["vpi_sub"])
    assert np.all(np.abs(vpi_sub - exact_sub) <= 4.5 * diag["vpi_sub_se"] + 2e-4)
    scores = bmps_multi_voc(alpha, beta, 0.02, (0.2, 0.3, 0.5, 4.0),
                            mc_samples=180_000, seed=6502, horizon=25)
    assert scores.shape == (3,)
    assert np.all(np.isfinite(scores))


def test_weight_parameterization_covers_simplex_and_cost_interval():
    horizon = 25
    for x in (
        np.array([0.0, 0.0, 0.0]),
        np.array([1.0, 1.0, 1.0]),
        np.array([0.25, 0.6, 0.5]),
        np.array([0.9, 0.1, 0.0]),
    ):
        w1, w2, w3, w4 = _weights_from_unit(x, horizon)
        assert all(0.0 <= w <= 1.0 for w in (w1, w2, w3))
        assert abs(w1 + w2 + w3 - 1.0) < 1e-12
        assert 1.0 <= w4 <= horizon


def test_mc_diagnostic_reports_sampling_uncertainty_and_reproducibility():
    args = dict(alpha=[1.0, 2.0, 3.0], beta=[2.0, 2.0, 1.0],
                cost=0.01, mc_samples=20_000, seed=6503)
    a = bmps_multi_feature_diagnostics(**args)
    b = bmps_multi_feature_diagnostics(**args)
    assert a["vpi"] == b["vpi"]
    assert np.array_equal(a["vpi_sub"], b["vpi_sub"])
    assert a["vpi_se"] >= 0.0
    assert np.all(a["vpi_sub_se"] >= 0.0)
