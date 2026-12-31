import numpy as np
import pytest
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
from aether_v6.budgeted_frozen_policy import train_budgeted_frozen_policy, exact_frozen_policy_value


def _env():
    return sample_bandit_tree(BanditTreeConfig(depth=3, reward_model='uncorrelated_uniform',
        uncorrelated_low=0.0, uncorrelated_high=1.0,
        uncorrelated_observation_noise_variance=0.02), 1001)


@pytest.mark.parametrize('allocation', ['balanced_random', 'policy_disagreement'])
def test_training_uses_exact_declared_budget_and_valid_policy(allocation):
    env = _env()
    policy, estimates, counts = train_budgeted_frozen_policy(env, 32, 91, allocation)
    assert int(counts.sum()) == 32
    assert estimates.shape == (env.n_arms,)
    assert set(policy) == {'', '0', '1', '00', '01', '10', '11'}
    assert set(policy.values()) <= {'LEFT', 'RIGHT'}
    assert np.all(counts >= 1)


def test_training_is_reproducible():
    env = _env()
    a = train_budgeted_frozen_policy(env, 24, 19, 'policy_disagreement')
    b = train_budgeted_frozen_policy(env, 24, 19, 'policy_disagreement')
    assert a[0] == b[0]
    assert np.array_equal(a[1], b[1])
    assert np.array_equal(a[2], b[2])


def test_exact_policy_value_is_bounded_by_optimal_q():
    env = _env()
    policy, _, _ = train_budgeted_frozen_policy(env, 32, 5)
    key = ('0', 'LEFT')
    value = exact_frozen_policy_value(env, key, policy)
    assert value <= env.leaf_state_action_values(1)[key] + 1e-12


def test_invalid_budget_and_allocation_rejected():
    env = _env()
    with pytest.raises(ValueError):
        train_budgeted_frozen_policy(env, env.n_arms-1, 1)
    with pytest.raises(ValueError):
        train_budgeted_frozen_policy(env, 16, 1, 'oracle')
