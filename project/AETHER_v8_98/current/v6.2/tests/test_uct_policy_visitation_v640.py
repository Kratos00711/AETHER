import numpy as np
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
from aether_v6.uct_rollout_sampler import UCTLeafRolloutSampler
from aether_v6.uct_policy_extraction import extract_uct_policy

def test_extraction_exposes_exact_visited_keys_and_counts():
    env = sample_bandit_tree(BanditTreeConfig(depth=3, reward_model="uncorrelated_uniform"), 123)
    sampler = UCTLeafRolloutSampler(env, 1, exploration=np.sqrt(2), seed=456)
    for _ in range(64):
        sampler.sample(("0", "LEFT"))
    policy, diag = extract_uct_policy(sampler, ("0", "LEFT"), fallback="left", seed=1)
    visited = set(diag["visited_state_keys"])
    fallback = set(policy) - visited
    assert visited.isdisjoint(fallback)
    assert set(diag["state_visit_counts"]) == visited
    assert all(isinstance(v, int) and v > 0 for v in diag["state_visit_counts"].values())
    assert diag["visited_states"] == len(visited)
    assert diag["fallback_states"] == len(fallback)
    assert diag["represented_states"] == len(policy)

def test_visit_masks_are_deterministic_for_identical_seed():
    env = sample_bandit_tree(BanditTreeConfig(depth=4, reward_model="uncorrelated_uniform"), 321)
    outputs=[]
    for _ in range(2):
        sampler=UCTLeafRolloutSampler(env,1,exploration=1.0,seed=654)
        for _ in range(80): sampler.sample(("1","RIGHT"))
        _,diag=extract_uct_policy(sampler,("1","RIGHT"),fallback="left",seed=9)
        outputs.append((diag["visited_state_keys"],diag["state_visit_counts"]))
    assert outputs[0] == outputs[1]

def test_fallback_states_are_not_reported_as_visited():
    env = sample_bandit_tree(BanditTreeConfig(depth=4, reward_model="uncorrelated_uniform"), 777)
    sampler=UCTLeafRolloutSampler(env,1,exploration=1.0,seed=888)
    _,diag=extract_uct_policy(sampler,("0","LEFT"),fallback="left",seed=4)
    assert diag["visited_state_keys"] == []
    assert diag["state_visit_counts"] == {}
    assert diag["fallback_states"] == diag["expected_reachable_states"]
