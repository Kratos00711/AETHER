import numpy as np
import pytest

from aether_v6.gaussian_posterior import GaussianPosterior
from aether_v6.stochastic_pst import (
    GaussianStochasticPartialSearchGraph, PSTOutcome,
    StochasticPSTAction, StochasticPSTNode, build_binary_stochastic_pst,
)


def test_stochastic_transition_static_backup_matches_hand_calculation():
    # At child 0, best leaf is 0.8; at child 1, best leaf is 0.2.
    child0 = StochasticPSTNode((
        StochasticPSTAction("a", (PSTOutcome(1.0, leaf_key="x", reward=0.0),)),
        StochasticPSTAction("b", (PSTOutcome(1.0, leaf_key="y"),)),
    ))
    child1 = StochasticPSTNode((
        StochasticPSTAction("a", (PSTOutcome(1.0, leaf_key="z"),)),
        StochasticPSTAction("b", (PSTOutcome(1.0, leaf_key="w"),)),
    ))
    root = StochasticPSTNode((
        StochasticPSTAction("LEFT", (PSTOutcome(.75, child=child0), PSTOutcome(.25, child=child1))),
        StochasticPSTAction("RIGHT", (PSTOutcome(.25, child=child0), PSTOutcome(.75, child=child1))),
    ))
    post = GaussianPosterior(np.array([.8, .1, .2, .0]), np.eye(4))
    pst = GaussianStochasticPartialSearchGraph(root, post, ("x", "y", "z", "w"))
    vals = pst.static_values()
    assert vals["LEFT"] == pytest.approx(.75 * .8 + .25 * .2)
    assert vals["RIGHT"] == pytest.approx(.25 * .8 + .75 * .2)


def test_binary_stochastic_pst_has_2_to_height_times_two_leaf_state_actions():
    root, leaves = build_binary_stochastic_pst(3, .75)
    assert len(leaves) == 16
    post = GaussianPosterior(np.zeros(16), np.eye(16))
    pst = GaussianStochasticPartialSearchGraph(root, post, leaves)
    assert pst.static_values() == {"LEFT": 0.0, "RIGHT": 0.0}


def test_one_step_voc_phi_is_nonnegative_in_expectation_and_reports_mc_se():
    root, leaves = build_binary_stochastic_pst(1, .75)
    # Deliberately correlated posterior so a single leaf computation updates
    # beliefs about several terminal state-actions.
    cov = np.array([[1.0, .45, .2, .1], [.45, 1.0, .1, .2],
                    [.2, .1, 1.0, .35], [.1, .2, .35, 1.0]])
    post = GaussianPosterior(np.array([.1, 0.0, .05, -.02]), cov)
    pst = GaussianStochasticPartialSearchGraph(root, post, leaves)
    z = np.random.default_rng(51).standard_normal(160_000)
    estimates = pst.all_candidate_voc_phi(.15, samples=len(z), seed=9)
    assert set(estimates) == set(leaves)
    assert all(np.isfinite(x.value) and x.standard_error > 0 for x in estimates.values())
    # Definition 3 is an expected maximum improvement; finite-MC negatives
    # are possible but should be within a conservative multiple of its SE.
    assert all(x.value >= -5 * x.standard_error for x in estimates.values())


def test_voc_phi_uses_common_random_numbers_and_is_reproducible():
    root, leaves = build_binary_stochastic_pst(1, .75)
    post = GaussianPosterior(np.array([.2, .1, .0, -.1]), np.eye(4))
    pst = GaussianStochasticPartialSearchGraph(root, post, leaves)
    a = pst.candidate_voc_phi(leaves[0], .2, samples=5000, seed=123)
    b = pst.candidate_voc_phi(leaves[0], .2, samples=5000, seed=123)
    assert a == b


def test_invalid_probabilities_and_leaf_mismatch_rejected():
    with pytest.raises(ValueError):
        StochasticPSTAction("bad", (PSTOutcome(.2, leaf_key="x"),))
    root, leaves = build_binary_stochastic_pst(1)
    with pytest.raises(ValueError):
        GaussianStochasticPartialSearchGraph(root, GaussianPosterior(np.zeros(4), np.eye(4)),
                                             tuple(leaves[:-1]) + (("missing", "LEFT"),))


def test_vectorized_predictive_posterior_means_match_scalar_conjugate_updates():
    root, leaves = build_binary_stochastic_pst(1, .75)
    cov = np.array([[1.0, .3, .2, .1], [.3, .8, .1, .05],
                    [.2, .1, .9, .4], [.1, .05, .4, .7]])
    prior = GaussianPosterior(np.array([.1, .2, -.1, .0]), cov)
    pst = GaussianStochasticPartialSearchGraph(root, prior, leaves)
    key = leaves[1]
    idx = leaves.index(key)
    noise = .25
    z = np.array([-2.0, -.5, 0.0, .75, 2.5])
    estimate = pst.candidate_voc_phi(key, noise, samples=len(z), standard_normals=z)
    pred_mean, pred_var = prior.predictive(np.eye(4)[idx], noise)
    direct = []
    base = max(pst.static_values().values())
    for zi in z:
        y = pred_mean + np.sqrt(pred_var) * zi
        post = prior.observe(np.eye(4)[idx], y, noise)
        direct.append(max(pst.static_values(post).values()) - base)
    # Reconstruct the same vectorized sample mean and standard error.
    assert estimate.value == pytest.approx(np.mean(direct), abs=1e-12)
    assert estimate.standard_error == pytest.approx(np.std(direct, ddof=1) / np.sqrt(len(z)), abs=1e-12)


def test_paper_height_four_pst_has_32_leaf_state_action_computations():
    root, leaves = build_binary_stochastic_pst(4, .75)
    assert len(leaves) == 32
    prior = GaussianPosterior(np.full(32, .5), np.eye(32) * .04)
    pst = GaussianStochasticPartialSearchGraph(root, prior, leaves)
    values = pst.static_values()
    assert values["LEFT"] == pytest.approx(.5)
    assert values["RIGHT"] == pytest.approx(.5)


def test_paper_height_four_static_pst_reconstructs_environment_exact_root_values():
    from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree

    env = sample_bandit_tree(BanditTreeConfig(depth=7, reward_model="uncorrelated_uniform"), 625)
    leaf_q = env.leaf_state_action_values(pst_height=4)
    root, leaves = build_binary_stochastic_pst(4, .75)
    mean = np.array([leaf_q[key] for key in leaves])
    # A zero-covariance posterior represents known leaf Q* values for this
    # cross-check; it is not used for candidate-computation evaluation.
    known = GaussianPosterior(mean, np.zeros((len(mean), len(mean))))
    pst = GaussianStochasticPartialSearchGraph(root, known, leaves)
    got = pst.static_values()
    expected = env.exact_action_values()
    assert got["LEFT"] == pytest.approx(expected["LEFT"], abs=1e-12)
    assert got["RIGHT"] == pytest.approx(expected["RIGHT"], abs=1e-12)


def test_voc_phi_selector_returns_highest_estimated_candidate_without_clipping():
    root, leaves = build_binary_stochastic_pst(1, .75)
    post = GaussianPosterior(np.array([.3, .0, -.1, .1]), np.eye(4) * .5)
    pst = GaussianStochasticPartialSearchGraph(root, post, leaves)
    best, best_estimate, all_estimates = pst.select_best_candidate_voc_phi(
        .2, samples=12_000, seed=99)
    assert best in leaves
    assert best_estimate == all_estimates[best]
    assert best_estimate.value == max(x.value for x in all_estimates.values())
