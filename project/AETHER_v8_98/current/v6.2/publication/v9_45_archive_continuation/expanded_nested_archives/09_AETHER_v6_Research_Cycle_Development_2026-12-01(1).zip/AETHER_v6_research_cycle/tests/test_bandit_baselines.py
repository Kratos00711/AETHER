import numpy as np
from aether_v6.bandit_baselines import ids_statistics, ids_distribution, kg_values, select_action

def test_ids_and_vids_are_valid_distributions():
    a=[2.,3.,4.]; b=[4.,3.,2.]
    for var in (False,True):
        p,stats=ids_distribution(a,b,n_samples=12000,seed=5,variance=var)
        assert np.all(p>=0) and np.isclose(p.sum(),1)
        assert np.isfinite(stats['information_ratio'])

def test_kg_nonnegative_and_zero_for_single_arm():
    assert np.all(kg_values([2.,3.],[3.,2.])>=-1e-12)
    assert kg_values([2.],[3.])[0] == 0

def test_selectors_return_valid_arm():
    for m in ('greedy','thompson','kg','ids','vids'):
        assert select_action(m,[2.,3.],[3.,2.],seed=9,ids_samples=10000) in (0,1)
