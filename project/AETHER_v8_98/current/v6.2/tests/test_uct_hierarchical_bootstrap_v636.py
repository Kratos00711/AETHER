import numpy as np
from experiments.uct_hierarchical_bootstrap_v636 import hierarchical_draw, percentile_ci

def test_hierarchical_draw_preserves_shape_and_cluster_resampling():
    x=np.arange(20,dtype=float).reshape(5,4)
    y=hierarchical_draw(x,np.random.default_rng(7))
    assert y.shape==x.shape
    assert all(any(set(row).issubset(set(source)) for source in x) for row in y)

def test_percentile_ci():
    assert percentile_ci([0,1,2,3,4])==[0.1,3.9]
