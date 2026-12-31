import numpy as np
import pytest
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
from aether_v6.rollout_decomposition import decompose_leaf_rollout


def _env(depth=3, noise=0.01):
    return sample_bandit_tree(BanditTreeConfig(depth=depth,
        reward_model="uncorrelated_uniform", uncorrelated_low=0.0,
        uncorrelated_high=1.0,
        uncorrelated_observation_noise_variance=noise), seed=9182)


def test_transition_component_matches_exact_successor_mixture():
    env = _env()
    result = decompose_leaf_rollout(env, ("0", "LEFT"), samples=30000, seed=7)
    assert result.q_star == pytest.approx(
        sum(p*v for p, v in zip(result.successor_probabilities, result.successor_values)))
    assert result.transition_variance == pytest.approx(
        sum(p*(v-result.q_star)**2 for p, v in zip(result.successor_probabilities, result.successor_values)))
    assert result.transition_variance >= 0


def test_oracle_control_mean_tracks_exact_q_and_noise_adds_variance():
    env = _env(noise=0.04)
    result = decompose_leaf_rollout(env, ("1", "RIGHT"), samples=50000, seed=8)
    assert abs(result.oracle_mean_noise_free - result.q_star) < 0.015
    assert abs(result.oracle_mean_noisy - result.q_star) < 0.02
    assert result.oracle_noisy_variance > result.oracle_noise_free_variance


def test_decomposition_rejects_invalid_inputs():
    env = _env()
    with pytest.raises(ValueError):
        decompose_leaf_rollout(env, ("0", "UP"), samples=10)
    with pytest.raises(ValueError):
        decompose_leaf_rollout(env, ("0", "LEFT"), samples=1)
