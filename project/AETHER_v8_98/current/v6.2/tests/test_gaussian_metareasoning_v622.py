import numpy as np
import pytest

from aether_v6.gaussian_posterior import GaussianPosterior
from aether_v6.gaussian_metareasoning import GaussianBanditState, GaussianMetareasoningMDP
from aether_v6.uct_mcts import run_uct


def make_mdp():
    prior = GaussianPosterior(np.array([0.50, 0.40]), np.diag([0.20, 0.20]))
    computations = {
        "measure_0": (np.array([1.0, 0.0]), 0.10),
        "measure_1": (np.array([0.0, 1.0]), 0.10),
    }
    return GaussianMetareasoningMDP(prior, computations)


def test_continuous_computation_updates_correlated_posterior():
    prior = GaussianPosterior(np.array([0.2, 0.7]), np.array([[0.4, 0.15], [0.15, 0.3]]))
    mdp = GaussianMetareasoningMDP(prior, {"joint": ([1.0, 1.0], 0.2)})
    state = mdp.root_state
    reward, child = mdp.sample_transition(state, "joint", np.random.default_rng(17))
    assert reward == 0.0
    post = child.posterior()
    assert np.linalg.eigvalsh(post.covariance).min() >= -1e-10
    assert not np.allclose(post.mean, prior.mean)
    assert np.allclose(post.covariance, prior.observe([1.0, 1.0], 0.0, 0.2).covariance)


def test_state_is_hashable_without_lossy_quantization():
    mdp = make_mdp()
    state = mdp.root_state
    assert hash(state) == hash(GaussianBanditState.from_posterior(state.posterior()))
    _, child = mdp.sample_transition(state, "measure_0", np.random.default_rng(3))
    assert child != state


def test_terminal_value_is_posterior_mean_recommendation_value():
    mdp = make_mdp()
    assert mdp.terminal_value(mdp.root_state) == pytest.approx(0.50)


def test_uct_optimizes_one_step_continuous_gaussian_computation():
    mdp = make_mdp()
    result = run_uct(mdp, mdp.root_state, horizon=1, simulations=16000,
                     exploration=1.0, seed=20261202)
    # For arm i, the posterior mean is Normal(mu_i, prior_var_i^2 /
    # (prior_var_i + noise_var)); compute E[max(updated mean_i, other mean)]
    # independently using a large, separately seeded vectorized reference.
    rng = np.random.default_rng(901)
    expected = {}
    for i, action in enumerate(("measure_0", "measure_1")):
        prior_var = 0.20
        noise = 0.10
        post_var = prior_var * noise / (prior_var + noise)
        post_mean_var = prior_var - post_var
        draws = rng.normal(0.50 if i == 0 else 0.40, np.sqrt(post_mean_var), size=500_000)
        other = 0.40 if i == 0 else 0.50
        expected[action] = float(np.maximum(draws, other).mean())
    for action in expected:
        assert abs(result.action_values[action] - expected[action]) < 0.012
    assert result.simulations == 16000
    assert sum(result.action_visits.values()) == 16000


def test_rejects_invalid_computation_specs():
    prior = GaussianPosterior(np.zeros(2), np.eye(2))
    with pytest.raises(ValueError):
        GaussianMetareasoningMDP(prior, {})
    with pytest.raises(ValueError):
        GaussianMetareasoningMDP(prior, {"bad": ([1.0], 0.1)})
    with pytest.raises(ValueError):
        GaussianMetareasoningMDP(prior, {"bad": ([1.0, 0.0], 0.0)})
