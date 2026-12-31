import numpy as np
import pytest

from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
from aether_v6.gaussian_posterior import GaussianPosterior
from aether_v6.uct_rollout_sampler import (
    UCTLeafRolloutSampler,
    update_gaussian_leaf_posterior,
)


def _env(seed=17):
    cfg = BanditTreeConfig(
        depth=3,
        reward_model="uncorrelated_uniform",
        uncorrelated_low=0.0,
        uncorrelated_high=1.0,
        uncorrelated_observation_noise_variance=0.0025,
    )
    return sample_bandit_tree(cfg, seed)


def test_one_leaf_sample_is_finite_and_tree_is_persistent():
    env = _env()
    sampler = UCTLeafRolloutSampler(env, pst_height=1, seed=9)
    key = ("0", "LEFT")
    first = sampler.sample(key)
    trees_after_first = sampler.tree_count
    second = sampler.sample(key)
    assert np.isfinite(first.value) and np.isfinite(second.value)
    # Regression: repeated traversal through an already-expanded terminal child
    # must return the accumulated rollout reward, not just terminal value zero.
    assert first.value > 0.0 and second.value > 0.0
    assert sampler._leaf_samples[key] == 2
    assert sampler.tree_count >= trees_after_first
    assert sampler.total_tree_simulations >= 1


def test_uct_rollout_mean_approaches_exact_leaf_q_value():
    env = _env(seed=22)
    sampler = UCTLeafRolloutSampler(env, pst_height=1, exploration=0.5, seed=31)
    key = ("0", "RIGHT")
    result = sampler.calibrate(key, samples=12000)
    assert abs(result.bias) < 0.045
    assert result.naive_iid_standard_error > 0
    assert result.sample_variance > 0
    assert result.samples == 12000


def test_independent_leaf_successors_keep_separate_persistent_trees():
    env = _env(seed=25)
    sampler = UCTLeafRolloutSampler(env, pst_height=1, seed=3)
    sampler.sample(("0", "LEFT"))
    sampler.sample(("1", "RIGHT"))
    assert sampler.tree_count >= 2
    assert sampler.total_tree_simulations >= 1


def test_gaussian_posterior_updates_from_rollout_observation():
    env = _env()
    sampler = UCTLeafRolloutSampler(env, pst_height=1, seed=11)
    key = ("0", "LEFT")
    obs = sampler.sample(key)
    leaves = (("0", "LEFT"), ("0", "RIGHT"), ("1", "LEFT"), ("1", "RIGHT"))
    prior = GaussianPosterior(np.zeros(4), np.eye(4))
    updated = update_gaussian_leaf_posterior(prior, leaves, obs, noise_variance=0.25)
    j = leaves.index(key)
    assert updated.mean[j] != 0.0
    assert updated.covariance[j, j] == pytest.approx(0.2)
    assert updated.mean.shape == (4,)


def test_posterior_update_rejects_unknown_leaf():
    env = _env()
    sampler = UCTLeafRolloutSampler(env, pst_height=1, seed=4)
    obs = sampler.sample(("0", "LEFT"))
    prior = GaussianPosterior(np.zeros(1), np.eye(1))
    with pytest.raises(ValueError):
        update_gaussian_leaf_posterior(prior, (("1", "RIGHT"),), obs, 0.2)


def test_sampler_rejects_wrong_pst_prefix_and_sample_count():
    env = _env()
    sampler = UCTLeafRolloutSampler(env, pst_height=1)
    with pytest.raises(ValueError):
        sampler.sample(("00", "LEFT"))
    with pytest.raises(ValueError):
        sampler.sample_many(("0", "LEFT"), 1)
