from functools import lru_cache

import numpy as np
import pytest

from aether_v6.bandit_baselines import kg_values


def _exact_terminal_dp(alpha, beta, remaining_samples):
    """Independent finite-horizon DP for terminal max posterior mean."""
    @lru_cache(None)
    def value(a_state, b_state, h):
        a = np.asarray(a_state, dtype=float)
        b = np.asarray(b_state, dtype=float)
        terminal = float(np.max(a / (a + b)))
        if h == 0:
            return terminal
        best = -np.inf
        for arm in range(len(a)):
            p_success = a[arm] / (a[arm] + b[arm])
            a_success = list(a_state)
            a_success[arm] += 1.0
            b_failure = list(b_state)
            b_failure[arm] += 1.0
            q = (p_success * value(tuple(a_success), b_state, h - 1)
                 + (1.0 - p_success) * value(a_state, tuple(b_failure), h - 1))
            best = max(best, q)
        return best

    a = tuple(float(x) for x in alpha)
    b = tuple(float(x) for x in beta)
    return value(a, b, int(remaining_samples))


def _exact_first_action_values(alpha, beta, horizon):
    a = tuple(float(x) for x in alpha)
    b = tuple(float(x) for x in beta)
    values = []
    for arm in range(len(a)):
        p = a[arm] / (a[arm] + b[arm])
        a_s = list(a); a_s[arm] += 1.0
        b_f = list(b); b_f[arm] += 1.0
        values.append(
            p * _exact_terminal_dp(a_s, b, horizon - 1)
            + (1.0 - p) * _exact_terminal_dp(a, b_f, horizon - 1)
        )
    return np.asarray(values)


def test_kg_is_exactly_one_step_but_not_claimed_as_two_step_optimal():
    # This posterior produces a unique one-step KG choice (arm 0), while
    # the exact two-observation terminal-utility DP chooses arm 1.
    alpha = np.array([1.0, 1.0, 2.0])
    beta = np.array([2.0, 3.0, 3.0])
    kg = kg_values(alpha, beta)
    two_step_q = _exact_first_action_values(alpha, beta, horizon=2)

    assert int(np.argmax(kg)) == 0
    assert int(np.argmax(two_step_q)) == 1
    np.testing.assert_allclose(kg, [1.0 / 30.0, 0.0, 0.0], atol=1e-14)
    np.testing.assert_allclose(two_step_q, [0.43333333333333335, 0.435, 0.43333333333333335], atol=1e-14)
    assert _exact_terminal_dp(alpha, beta, 1) == pytest.approx(
        max(np.asarray(alpha) / (np.asarray(alpha) + np.asarray(beta))) + max(kg)
    )


@pytest.mark.parametrize("alpha,beta", [
    ([], []),
    ([1.0, 2.0], [1.0]),
    ([0.0], [1.0]),
    ([1.0], [-0.1]),
    ([float("nan")], [1.0]),
    ([1.0], [float("inf")]),
    ([[1.0]], [[1.0]]),
])
def test_kg_rejects_invalid_beta_posterior_inputs(alpha, beta):
    with pytest.raises(ValueError):
        kg_values(alpha, beta)


def test_kg_values_are_nonnegative_and_permutation_equivariant():
    alpha = np.array([0.5, 2.0, 4.0, 1.5])
    beta = np.array([3.0, 1.0, 2.0, 4.5])
    values = kg_values(alpha, beta)
    assert np.all(values >= -1e-14)
    permutation = np.array([3, 1, 0, 2])
    np.testing.assert_allclose(
        kg_values(alpha[permutation], beta[permutation]),
        values[permutation], atol=1e-14,
    )
