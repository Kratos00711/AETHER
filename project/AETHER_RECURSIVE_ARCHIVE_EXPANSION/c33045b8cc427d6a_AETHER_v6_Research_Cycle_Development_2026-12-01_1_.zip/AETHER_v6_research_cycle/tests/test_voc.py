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
