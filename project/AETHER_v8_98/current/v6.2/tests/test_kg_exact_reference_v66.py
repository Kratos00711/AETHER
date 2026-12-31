import numpy as np

from aether_v6.bandit_baselines import kg_values


def test_kg_matches_exhaustive_one_step_bernoulli_posterior_enumeration():
    alpha = np.array([2.0, 5.0, 3.0])
    beta = np.array([5.0, 2.0, 4.0])
    mu = alpha / (alpha + beta)
    baseline = float(mu.max())
    expected = []
    for i in range(len(alpha)):
        p_success = alpha[i] / (alpha[i] + beta[i])
        after_success = mu.copy()
        after_failure = mu.copy()
        after_success[i] = (alpha[i] + 1) / (alpha[i] + beta[i] + 1)
        after_failure[i] = alpha[i] / (alpha[i] + beta[i] + 1)
        # Enumerate the complete Bernoulli predictive support {0, 1}.
        expected.append(
            p_success * max(after_success)
            + (1.0 - p_success) * max(after_failure)
            - baseline
        )
    np.testing.assert_allclose(kg_values(alpha, beta), expected, atol=1e-14)


def test_kg_is_symmetric_under_arm_permutation():
    alpha = np.array([2.0, 5.0, 3.0])
    beta = np.array([5.0, 2.0, 4.0])
    permutation = np.array([2, 0, 1])
    original = kg_values(alpha, beta)
    permuted = kg_values(alpha[permutation], beta[permutation])
    np.testing.assert_allclose(permuted, original[permutation], atol=1e-14)
