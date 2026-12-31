import pytest
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
from aether_v6.uct_rollout_sampler import UCTLeafRolloutSampler
from aether_v6.uct_policy_extraction import extract_uct_policy


def _sampler():
    env = sample_bandit_tree(BanditTreeConfig(depth=3, reward_model='uncorrelated_uniform',
        uncorrelated_low=0.0, uncorrelated_high=1.0,
        uncorrelated_observation_noise_variance=0.01), 44)
    sampler = UCTLeafRolloutSampler(env, 1, exploration=0.5, seed=7)
    sampler.sample_many(('0', 'LEFT'), 16)
    return sampler


def test_extraction_covers_only_reachable_states_and_reports_fallback():
    sampler = _sampler()
    policy, d = extract_uct_policy(sampler, ('0', 'LEFT'), fallback='left')
    assert set(policy) <= {'00', '01'}
    assert d['visited_states'] + d['fallback_states'] == d['represented_states']
    assert d['fallback_fraction'] >= 0
    assert d['expected_reachable_states'] == 2


def test_fallback_variants_are_valid_and_reproducible():
    sampler = _sampler()
    for fallback in ('left', 'right', 'random'):
        a, da = extract_uct_policy(sampler, ('0', 'LEFT'), fallback=fallback, seed=19)
        b, db = extract_uct_policy(sampler, ('0', 'LEFT'), fallback=fallback, seed=19)
        assert a == b and da == db
        assert set(a.values()) <= {'LEFT', 'RIGHT'}


def test_invalid_fallback_rejected():
    with pytest.raises(ValueError):
        extract_uct_policy(_sampler(), ('0', 'LEFT'), fallback='oracle')
