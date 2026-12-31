import numpy as np
import pytest
from aether_v6.voc import GaussianBanditTree
from aether_v6.voc_reference import (
    expected_max_independent_normals,
    voc_quadrature_reference,
)


def test_expected_max_two_identical_normals_closed_form():
    # E[max(N(0,1), N(0,1))] = 1/sqrt(pi).
    got = expected_max_independent_normals([0.0, 0.0], [1.0, 1.0])
    assert got == pytest.approx(1.0 / np.sqrt(np.pi), abs=2e-9)


def test_dynamic_voc_quadrature_converges_with_outer_order():
    args = ([[0, 1], [2]], [0.05, -0.02, 0.01], [0.30, 0.18, 0.22], 0.12, 0)
    q48 = voc_quadrature_reference(*args, kind="dynamic", outer_order=48)
    q80 = voc_quadrature_reference(*args, kind="dynamic", outer_order=80)
    q120 = voc_quadrature_reference(*args, kind="dynamic", outer_order=120)
    assert np.isfinite(q120)
    assert q120 >= -1e-8
    assert abs(q120 - q80) < 2e-6
    assert abs(q120 - q48) < 2e-5


def test_static_voc_quadrature_agrees_with_large_mc():
    groups = [[0, 1], [2]]
    means = [0.05, -0.02, 0.01]
    variances = [0.30, 0.18, 0.22]
    noise = 0.12
    ref = voc_quadrature_reference(groups, means, variances, noise, 0,
                                   kind="static", outer_order=96)
    tree = GaussianBanditTree(groups, means, variances, noise)
    estimates = [tree.voc(0, "static", samples=50000, seed=s) for s in range(11, 16)]
    assert abs(np.mean(estimates) - ref) < 0.004


def test_dynamic_voc_quadrature_agrees_with_nested_mc_within_mc_uncertainty():
    groups = [[0, 1], [2]]
    means = [0.05, -0.02, 0.01]
    variances = [0.30, 0.18, 0.22]
    noise = 0.12
    ref = voc_quadrature_reference(groups, means, variances, noise, 0,
                                   kind="dynamic", outer_order=96)
    tree = GaussianBanditTree(groups, means, variances, noise)
    estimates = [tree.voc(0, "dynamic", samples=12000, seed=s) for s in (31, 47, 59, 71)]
    # Nested-MC is deliberately noisy; this is a broad validation tolerance,
    # not a claim that the reference and estimator are identical at finite N.
    assert abs(np.mean(estimates) - ref) < 0.025


def test_quadrature_reference_rejects_invalid_inputs():
    with pytest.raises(ValueError):
        expected_max_independent_normals([0.0, np.nan], [1.0, 1.0])
    with pytest.raises(ValueError):
        voc_quadrature_reference([[0], [1]], [0.0, 0.0], [1.0, 1.0], 0.2,
                                 0, outer_order=8)



def test_dynamic_voc_chunked_inner_mc_matches_single_batch_reference():
    tree = GaussianBanditTree([[0, 1], [2]], [0.05, -0.02, 0.01],
                              [0.30, 0.18, 0.22], 0.12)
    samples = 513
    seed = 73
    leaf = 1
    before = tree.dynamic_root_values(samples=samples, seed=seed ^ 0xD1A6)
    base = float(np.max(before))
    group_index = next(i for i, group in enumerate(tree.groups) if leaf in group)
    group = np.asarray(tree.groups[group_index], dtype=int)
    other = float(np.max(np.delete(before, group_index)))
    local_index = int(np.flatnonzero(group == leaf)[0])
    prior_var = float(tree.var[leaf])
    post_var = prior_var * tree.noise / (prior_var + tree.noise)
    gain = prior_var / (prior_var + tree.noise)
    observations = np.random.default_rng(seed).normal(
        tree.mu[leaf], np.sqrt(prior_var + tree.noise), size=samples
    )
    post_mu = tree.mu[leaf] + gain * (observations - tree.mu[leaf])
    inner_samples = max(256, min(2048, samples))
    rng = np.random.default_rng(seed ^ 0x51A71C)
    loc = np.broadcast_to(tree.mu[group], (samples, inner_samples, len(group))).copy()
    scale = np.broadcast_to(np.sqrt(tree.var[group]),
                            (samples, inner_samples, len(group))).copy()
    loc[:, :, local_index] = post_mu[:, None]
    scale[:, :, local_index] = np.sqrt(post_var)
    draws = rng.normal(loc=loc, scale=scale)
    expected = float(np.mean(np.maximum(np.max(draws, axis=2).mean(axis=1), other) - base))
    actual = tree.voc(leaf, "dynamic", samples=samples, seed=seed)
    assert actual == pytest.approx(expected, abs=1e-12)
