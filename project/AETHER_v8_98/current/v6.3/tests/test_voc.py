import numpy as np
from aether_v6.voc import GaussianBanditTree

def test_tree_partition_and_nonnegative_voc():
    t=GaussianBanditTree([[0,1],[2,3]],[0.,0.,.1,-.1],[1.,1.,1.,1.],.2)
    for kind in ('static','dynamic'):
        vals=[t.voc(i,kind,samples=500,seed=3) for i in range(4)]
        assert np.all(np.asarray(vals)>=0)

def test_computation_updates_only_selected_leaf():
    t=GaussianBanditTree([[0,1],[2,3]],[0.,0.,0.,0.],[1.,1.,1.,1.],.1)
    before=t.var.copy(); t.observe(2,1.0)
    assert t.var[2]<before[2]
    assert np.allclose(t.var[[0,1,3]],before[[0,1,3]])


def test_voc_problem_does_not_leak_latent_values_to_planner():
    from aether_v6.voc_experiment import _problem, PRIOR_MEAN, PRIOR_VARIANCE

    tree, truth = _problem(12345)
    assert np.allclose(tree.mu, PRIOR_MEAN)
    assert np.allclose(tree.var, PRIOR_VARIANCE)
    assert truth.shape == (8,)
    assert not np.allclose(truth, tree.mu)


def test_voc_pilot_uses_valid_latent_world_and_nonnegative_regret():
    from aether_v6.voc_experiment import run_voc_pilot

    rows = run_voc_pilot([11, 12], budget=4, samples=300)
    assert len(rows) == 8
    assert all(row["simple_regret"] >= -1e-12 for row in rows)
    for seed in (11, 12):
        same_world = [row["latent_leaf_values"] for row in rows if row["seed"] == seed]
        assert all(np.allclose(same_world[0], x) for x in same_world[1:])


def test_dynamic_voc_is_reproducible_and_finite():
    t = GaussianBanditTree([[0, 1], [2, 3]], [0., 0., 0., 0.],
                           [.0225] * 4, .2)
    a = t.voc(0, 'dynamic', samples=256, seed=77)
    b = t.voc(0, 'dynamic', samples=256, seed=77)
    assert np.isfinite(a)
    assert a >= 0
    assert a == b


def test_voc_supports_more_than_two_root_groups():
    tree = GaussianBanditTree(
        groups=((0, 1), (2, 3), (4, 5)),
        means=(0.1, 0.2, 0.0, 0.1, -0.1, 0.0),
        variances=(0.5,) * 6,
        noise_variance=0.2,
    )
    # All leaves must yield finite, nonnegative one-step values for both
    # variants; in particular, groups other than the changed group remain
    # represented in the global root maximum.
    for kind in ('static', 'dynamic'):
        for leaf in range(6):
            value = tree.voc(leaf, kind=kind, samples=512, seed=100 + leaf)
            assert np.isfinite(value)
            assert value >= 0.0
