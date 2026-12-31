import numpy as np
import pytest
from aether_v6.bandit_baselines import kg_values, ids_statistics
from aether_v6.ids_quadrature import beta_bernoulli_ids_reference
from aether_v6.comparator_toy_validation_v744 import tiny_meta_value_reference
from aether_v6.bmps import exact_meta_dp

@pytest.mark.parametrize('a,b',[
    ([1,1],[1,1]),([2,5],[5,2]),([0.7,1.3],[1.1,0.9]),
    ([3,2,4],[2,3,1]),([1.5,4,2],[3,1.5,5]),
])
def test_kg_is_nonnegative_and_matches_independent_reference(a,b):
    x=kg_values(a,b); y=__import__('aether_v6.comparator_toy_validation_v744',fromlist=['beta_bernoulli_kg_reference']).beta_bernoulli_kg_reference(a,b)
    assert np.all(x>=-1e-12)
    assert np.allclose(x,y,atol=2e-13,rtol=0)

@pytest.mark.parametrize('a,b',[
    ([1,1],[1,1]),([2,3],[3,2]),([1.2,2.7],[2.1,1.4]),
])
def test_ids_quadrature_probabilities_normalize_and_information_is_nonnegative(a,b):
    d,mi,vi,p=beta_bernoulli_ids_reference(a,b)
    assert abs(float(p.sum())-1)<1e-8
    assert np.all(d>=-2e-7) and np.all(mi>=-2e-7) and np.all(vi>=-2e-7)

@pytest.mark.parametrize('cost,h',[(0.0,0),(0.01,1),(0.04,2),(0.2,3)])
def test_tiny_bmps_dp_matches_independent_reference_grid(cost,h):
    a=(1,2); b=(2,1)
    got=exact_meta_dp(a,b,cost,h+1)['value']
    ref=tiny_meta_value_reference(a,b,cost,h)
    assert abs(got-ref)<1e-13
