import numpy as np
import pytest
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
from aether_v6.frozen_policy import (exact_optimal_actions, train_majority_frozen_policy,
                                     evaluate_frozen_policy)


def test_exact_policy_covers_all_internal_states_and_valid_actions():
    env = sample_bandit_tree(BanditTreeConfig(depth=3, reward_model="uncorrelated_uniform"), 1)
    policy = exact_optimal_actions(env)
    assert len(policy) == 1 + 2 + 4
    assert set(policy.values()) <= {"LEFT", "RIGHT"}


def test_majority_policy_is_deterministic_and_depth_consistent():
    c = BanditTreeConfig(depth=2, reward_model="uncorrelated_uniform")
    worlds = [sample_bandit_tree(c, i) for i in range(5)]
    p1 = train_majority_frozen_policy(worlds)
    p2 = train_majority_frozen_policy(worlds)
    assert p1 == p2
    assert set(p1) == {"", "0", "1"}


def test_frozen_policy_evaluation_reproducible_and_finite():
    env = sample_bandit_tree(BanditTreeConfig(depth=3, reward_model="uncorrelated_uniform"), 7)
    policy = exact_optimal_actions(env)
    a = evaluate_frozen_policy(env, ("0", "LEFT"), policy, 100, 99, noisy_reward=False)
    b = evaluate_frozen_policy(env, ("0", "LEFT"), policy, 100, 99, noisy_reward=False)
    assert np.array_equal(a, b)
    assert np.all(np.isfinite(a))


def test_frozen_policy_rejects_missing_action():
    env = sample_bandit_tree(BanditTreeConfig(depth=3, reward_model="uncorrelated_uniform"), 8)
    with pytest.raises(ValueError):
        evaluate_frozen_policy(env, ("0", "LEFT"), {}, 10, 1)


def test_same_world_training_uses_noisy_samples_and_is_reproducible():
    from aether_v6.frozen_policy import train_frozen_policy_from_arm_observations
    env = sample_bandit_tree(BanditTreeConfig(depth=3, reward_model="uncorrelated_uniform"), 91)
    p1, e1 = train_frozen_policy_from_arm_observations(env, 20, 123)
    p2, e2 = train_frozen_policy_from_arm_observations(env, 20, 123)
    assert p1 == p2
    assert np.array_equal(e1, e2)
    assert len(e1) == env.n_arms
    assert set(p1.values()) <= {"LEFT", "RIGHT"}


def test_same_world_training_rejects_invalid_arguments():
    from aether_v6.frozen_policy import train_frozen_policy_from_arm_observations
    env = sample_bandit_tree(BanditTreeConfig(depth=2, reward_model="uncorrelated_uniform"), 92)
    with pytest.raises(ValueError):
        train_frozen_policy_from_arm_observations(env, 0, 1)
    with pytest.raises(ValueError):
        train_frozen_policy_from_arm_observations(env, 2, True)
