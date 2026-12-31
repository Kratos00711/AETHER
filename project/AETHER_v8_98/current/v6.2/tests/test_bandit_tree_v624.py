import numpy as np
import pytest

from aether_v6.bandit_tree import BanditTreeConfig, StochasticBanditTree, sample_bandit_tree


def test_depth_one_exact_q_matches_hand_calculation():
    env = StochasticBanditTree(BanditTreeConfig(depth=1), np.array([0.2, 0.8]))
    q = env.exact_action_values()
    assert q["LEFT"] == pytest.approx(0.75 * 0.2 + 0.25 * 0.8)
    assert q["RIGHT"] == pytest.approx(0.75 * 0.8 + 0.25 * 0.2)
    assert env.exact_optimal_root_action() == "RIGHT"
    assert env.objective_simple_regret("LEFT") == pytest.approx(0.30)


def test_depth_two_exact_dp_matches_explicit_bottom_up_values():
    means = np.array([0.1, 0.4, 0.8, 0.2])
    env = StochasticBanditTree(BanditTreeConfig(depth=2), means)
    p = 0.75
    v0 = max(p * .1 + (1-p) * .4, p * .4 + (1-p) * .1)
    v1 = max(p * .8 + (1-p) * .2, p * .2 + (1-p) * .8)
    expected = {"LEFT": p*v0+(1-p)*v1, "RIGHT": p*v1+(1-p)*v0}
    assert env.exact_action_values() == pytest.approx(expected)


def test_transition_frequency_matches_requested_subtree_probability():
    env = StochasticBanditTree(BanditTreeConfig(depth=2), np.array([.1,.2,.3,.4]))
    rng = np.random.default_rng(1234)
    n = 100_000
    left = sum(env.sample_transition("", "LEFT", rng) == "0" for _ in range(n))
    assert left / n == pytest.approx(.75, abs=.004)


def test_correlated_prior_kernel_is_symmetric_unit_diagonal_psd():
    cov = StochasticBanditTree.rbf_covariance(depth=4, length_scale=1.0)
    assert cov.shape == (16, 16)
    assert np.allclose(cov, cov.T)
    assert np.allclose(np.diag(cov), 1.0)
    assert np.linalg.eigvalsh(cov).min() > -1e-10
    assert cov[0, 0b0001] > cov[0, 0b1111]


def test_paper_setting_generates_128_arms_and_reproducible_instances():
    cfg = BanditTreeConfig(depth=7, reward_model="correlated_gaussian")
    a = sample_bandit_tree(cfg, 99)
    b = sample_bandit_tree(cfg, 99)
    assert a.n_arms == 128
    assert np.array_equal(a.arm_means, b.arm_means)
    assert a.observation_noise_variance == pytest.approx(.1)
    assert a.observation_noise_sd == pytest.approx(np.sqrt(.1))
    assert a.exact_action_values() == pytest.approx(b.exact_action_values())


def test_uncorrelated_setting_uses_uniform_means_and_lower_noise():
    cfg = BanditTreeConfig(depth=7, reward_model="uncorrelated_uniform")
    env = sample_bandit_tree(cfg, 11)
    assert env.n_arms == 128
    assert np.all((env.arm_means >= .45) & (env.arm_means <= .55))
    assert env.observation_noise_variance == pytest.approx(.01)
    assert env.observation_noise_sd == pytest.approx(.1)


def test_rollout_returns_terminal_arm_observation_and_path():
    env = StochasticBanditTree(BanditTreeConfig(depth=3), np.array([.1,.2,.3,.4,.5,.6,.7,.8]))
    arm, obs, path = env.sample_rollout("", lambda _: "RIGHT", np.random.default_rng(7))
    assert len(path) == 4
    assert len(path[-1]) == 3
    assert arm == int(path[-1], 2)
    assert np.isfinite(obs)


@pytest.mark.parametrize("kwargs", [
    {"depth": 0}, {"depth": 2.5}, {"correct_transition_probability": .4},
    {"rbf_length_scale": 0}, {"reward_model": "unknown"},
])
def test_invalid_config_rejected(kwargs):
    with pytest.raises((ValueError, TypeError)):
        BanditTreeConfig(**kwargs)


def test_invalid_state_action_and_arm_rejected():
    env = StochasticBanditTree(BanditTreeConfig(depth=2), np.array([.1,.2,.3,.4]))
    rng = np.random.default_rng(1)
    with pytest.raises(ValueError): env.sample_transition("00", "LEFT", rng)
    with pytest.raises(ValueError): env.sample_transition("", "UP", rng)
    with pytest.raises(ValueError): env.sample_arm_observation(4, rng)
    with pytest.raises(ValueError): env.sample_rollout("001", lambda _: "LEFT", rng)


def test_observation_noise_empirical_variance_matches_paper_second_parameter():
    means = np.zeros(2)
    cfg = BanditTreeConfig(depth=1, reward_model="uncorrelated_uniform")
    env = StochasticBanditTree(cfg, means)
    rng = np.random.default_rng(202625)
    samples = np.array([env.sample_arm_observation(0, rng) for _ in range(150_000)])
    assert samples.var(ddof=1) == pytest.approx(.01, abs=.0006)
