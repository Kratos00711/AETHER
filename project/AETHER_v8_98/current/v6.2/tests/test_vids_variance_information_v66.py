import numpy as np

from aether_v6.bandit_baselines import posterior_samples, ids_statistics


def test_vids_variance_information_matches_conditional_mean_definition():
    alpha = np.array([2.0, 5.0, 3.0])
    beta = np.array([5.0, 2.0, 4.0])
    n = 50000
    seed = 731
    theta = posterior_samples(alpha, beta, n=n, seed=seed)
    optimal = np.argmax(theta, axis=1)
    expected = []
    for action in range(theta.shape[1]):
        marginal = theta[:, action].mean()
        conditional_means = []
        probabilities = []
        for best_arm in range(theta.shape[1]):
            mask = optimal == best_arm
            probabilities.append(mask.mean())
            conditional_means.append(theta[mask, action].mean() if mask.any() else 0.0)
        probabilities = np.asarray(probabilities)
        conditional_means = np.asarray(conditional_means)
        expected.append(np.sum(probabilities * (conditional_means - marginal) ** 2))

    _, _, vinfo, _ = ids_statistics(alpha, beta, n_samples=n, seed=seed)
    np.testing.assert_allclose(vinfo, expected, rtol=1e-12, atol=1e-12)


def test_vids_information_is_action_specific_and_nonnegative():
    _, _, vinfo, _ = ids_statistics(
        [2.0, 5.0, 3.0], [5.0, 2.0, 4.0], n_samples=50000, seed=731
    )
    assert np.all(vinfo >= 0.0)
    assert np.ptp(vinfo) > 1e-5


def test_vids_zero_when_optimal_arm_identity_is_constant():
    # One action is the only possible optimum, so conditioning on A* cannot
    # change any action's posterior expected reward.
    _, _, vinfo, pstar = ids_statistics(
        [1000.0, 1.0], [1.0, 1000.0], n_samples=50000, seed=91
    )
    assert pstar[0] > 0.999
    assert np.max(vinfo) < 1e-5
