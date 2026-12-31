import numpy as np
import pytest

from aether_v6.gaussian_posterior import GaussianPosterior
from aether_v6.partial_search_graph import PSTAction, PSTNode, GaussianPartialSearchGraph


def test_boxes_counterexample_reproduces_static_dynamic_jensen_gap():
    # Root chooses a room; after entering, one box is selected. Two boxes
    # create E[max(X1,X2)] > max(E[X1],E[X2]) despite identical means.
    root = PSTNode((
        PSTAction("small_room", child=PSTNode((PSTAction("x", leaf_key="x"),))),
        PSTAction("large_room", child=PSTNode((
            PSTAction("y1", leaf_key="y1"), PSTAction("y2", leaf_key="y2")))),
    ))
    prior = GaussianPosterior(np.zeros(3), np.eye(3))
    pst = GaussianPartialSearchGraph(root, prior, ("x", "y1", "y2"))
    static = pst.static_values()
    dynamic, se = pst.dynamic_values(samples=250_000, seed=29)
    assert static == {"small_room": 0.0, "large_room": 0.0}
    assert dynamic["small_room"] == pytest.approx(0.0, abs=0.006)
    assert dynamic["large_room"] == pytest.approx(1 / np.sqrt(np.pi), abs=0.006)
    assert dynamic["large_room"] > dynamic["small_room"] + 0.5
    assert se["large_room"] < 0.002


def test_expected_post_computation_static_values_obey_paper_bounds():
    root = PSTNode((
        PSTAction("left", child=PSTNode((
            PSTAction("l1", leaf_key="l1"), PSTAction("l2", leaf_key="l2")))),
        PSTAction("right", child=PSTNode((
            PSTAction("r1", leaf_key="r1"), PSTAction("r2", leaf_key="r2")))),
    ))
    mean = np.array([0.2, 0.1, 0.15, 0.05])
    cov = np.array([[1.0, .25, .1, 0], [.25, .8, 0, .1],
                    [.1, 0, .9, .2], [0, .1, .2, .7]])
    prior = GaussianPosterior(mean, cov)
    pst = GaussianPartialSearchGraph(root, prior, ("l1", "l2", "r1", "r2"))
    phi = pst.static_values()
    psi, psi_se = pst.dynamic_values(samples=300_000, seed=81)
    expected_phi, expected_se = pst.expected_one_computation_static_values(
        "l1", noise_variance=0.3, samples=120_000, seed=82)
    for action in phi:
        assert expected_phi[action] >= phi[action] - 0.004
        assert expected_phi[action] <= psi[action] + 0.008
        assert expected_se[action] < 0.004
        assert psi_se[action] < 0.003


def test_leaf_computation_updates_correlated_leaf_values():
    root = PSTNode((PSTAction("a", leaf_key="a"), PSTAction("b", leaf_key="b")))
    prior = GaussianPosterior(np.array([0.0, 0.0]), np.array([[1.0, .6], [.6, 1.0]]))
    pst = GaussianPartialSearchGraph(root, prior, ("a", "b"))
    _, post = pst.sample_leaf_computation("a", 0.2, np.random.default_rng(5))
    assert post.covariance[1, 1] < prior.covariance[1, 1]
    assert post.mean[1] != pytest.approx(0.0)
    assert post.covariance[0, 1] < prior.covariance[0, 1]


def test_rejects_leaf_index_and_action_definition_errors():
    with pytest.raises(ValueError):
        PSTAction("bad", child=None, leaf_key=None)
    with pytest.raises(ValueError):
        GaussianPartialSearchGraph(PSTNode((PSTAction("a", leaf_key="x"),)),
                                   GaussianPosterior(np.zeros(1), np.eye(1)), ("y",))
    with pytest.raises(ValueError):
        PSTNode((PSTAction("a", leaf_key="x"), PSTAction("a", leaf_key="y")))
