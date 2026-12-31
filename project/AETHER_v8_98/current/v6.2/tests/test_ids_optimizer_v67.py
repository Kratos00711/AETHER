import numpy as np
import pytest

from aether_v6.bandit_baselines import _best_two_point_mix, _mixture_information_ratio


def _ratio(p, d, g):
    numerator = float(np.dot(p, d))
    denominator = float(np.dot(p, g))
    if denominator == 0:
        return 0.0 if numerator == 0 else np.inf
    return numerator * numerator / denominator


def _dense_pair_reference(d, g, resolution=20001):
    """Independent dense-grid reference, vectorized without changing its grid."""
    best = np.inf
    q = np.linspace(0.0, 1.0, resolution)
    for i in range(len(d)):
        best = min(best, _ratio(np.eye(len(d))[i], d, g))
        for j in range(i + 1, len(d)):
            dbar = q * d[i] + (1.0 - q) * d[j]
            gbar = q * g[i] + (1.0 - q) * g[j]
            values = np.divide(dbar * dbar, gbar,
                               out=np.full_like(dbar, np.inf), where=gbar > 0)
            values[(gbar == 0) & (dbar == 0)] = 0.0
            best = min(best, float(np.min(values)))
    return best


@pytest.mark.parametrize("k", [2, 3, 4, 5])
def test_analytic_pair_optimizer_matches_independent_dense_pair_reference(k):
    rng = np.random.default_rng(20261200 + k)
    for _ in range(20):
        d = rng.uniform(0.0, 1.0, size=k)
        g = 10.0 ** rng.uniform(-5.0, 0.0, size=k)
        p = _best_two_point_mix(d, g)
        assert np.all(p >= 0)
        assert np.isclose(p.sum(), 1.0)
        got = _ratio(p, d, g)
        ref = _dense_pair_reference(d, g, resolution=2001)
        assert got <= ref + 1e-9 * max(1.0, abs(ref))


def test_optimizer_handles_zero_information_and_zero_regret_conventions():
    p = _best_two_point_mix([0.0, 0.4], [0.0, 0.2])
    assert _ratio(p, np.array([0.0, 0.4]), np.array([0.0, 0.2])) == 0.0

    p = _best_two_point_mix([0.3, 0.5], [0.0, 0.0])
    assert np.isclose(p.sum(), 1.0)
    assert np.isinf(_ratio(p, np.array([0.3, 0.5]), np.array([0.0, 0.0])))


@pytest.mark.parametrize("d,g", [
    ([1.0, np.nan], [0.1, 0.2]),
    ([1.0, np.inf], [0.1, 0.2]),
    ([1.0, -0.1], [0.1, 0.2]),
    ([1.0, 0.1], [0.1, -0.2]),
    ([1.0], [0.1, 0.2]),
    ([], []),
])
def test_optimizer_rejects_invalid_inputs(d, g):
    with pytest.raises(ValueError):
        _best_two_point_mix(d, g)


def test_optimizer_returns_at_most_two_positive_weights():
    p = _best_two_point_mix([0.1, 0.4, 0.3, 0.2], [0.02, 0.5, 0.1, 0.03])
    assert np.count_nonzero(p > 1e-12) <= 2


def test_information_ratio_diagnostics_do_not_hide_zero_information():
    assert np.isinf(_mixture_information_ratio([1.0, 0.0], [0.2, 0.4], [0.0, 0.1]))
    assert _mixture_information_ratio([1.0, 0.0], [0.0, 0.4], [0.0, 0.1]) == 0.0
