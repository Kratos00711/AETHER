import numpy as np
from aether_v6.bandit_baselines import kg_values, ids_statistics
from aether_v6.ids_quadrature import beta_bernoulli_ids_reference
from aether_v6.bmps import exact_meta_dp
from aether_v6.comparator_toy_validation_v744 import (
    beta_bernoulli_kg_reference, tiny_meta_value_reference,
    expected_max_two_normals_reference, static_two_leaf_voc_reference,
)
from aether_v6.voc import GaussianBanditTree
from aether_v6.arena import StatefulSpec
from aether_v6.bamcp import bamcp_search


def test_kg_matches_independent_one_step_predictive_enumeration():
    a=np.array([1.5,3.,2.]); b=np.array([2.5,1.,4.])
    assert np.allclose(kg_values(a,b),beta_bernoulli_kg_reference(a,b),rtol=0,atol=1e-13)


def test_ids_quadrature_matches_independent_mc_toy_reference():
    a=np.array([2.,3.]); b=np.array([3.,2.])
    ref=beta_bernoulli_ids_reference(a,b)
    mc=ids_statistics(a,b,n_samples=350_000,seed=744)
    for x,y in zip(ref,mc):
        assert np.allclose(x,y,atol=0.009,rtol=0.025)


def test_exact_meta_dp_matches_independent_tiny_bellman_recursion():
    a=(2,1); b=(1,2); cost=0.035; computations=2
    production=exact_meta_dp(a,b,cost,computations+1)
    reference=tiny_meta_value_reference(a,b,cost,computations)
    assert abs(production['value']-reference)<1e-13


def test_gaussian_expected_max_identity_and_static_voc_reference():
    mu=np.array([0.1,0.25]); var=np.array([0.4,0.7]); noise=0.3
    analytic=expected_max_two_normals_reference(mu,var)
    # Independent high-accuracy integration identity for the prior max.
    from scipy.integrate import quad
    from scipy.special import ndtr
    def cdfprod(x):
        return ndtr((x-mu[0])/np.sqrt(var[0]))*ndtr((x-mu[1])/np.sqrt(var[1]))
    pivot=float(max(mu))
    left=quad(cdfprod,-np.inf,pivot,epsabs=1e-10)[0]
    right=quad(lambda x:1-cdfprod(x),pivot,np.inf,epsabs=1e-10)[0]
    assert abs(analytic-(pivot-left+right))<2e-8
    tree=GaussianBanditTree(((0,1),),mu,var,noise)
    ref=static_two_leaf_voc_reference(mu,var,noise,0)
    mc=tree.voc(0,'static',samples=350_000,seed=744)
    assert abs(mc-ref)<0.008


def test_bamcp_root_simulation_budget_and_tree_expansion_invariant():
    spec=StatefulSpec('toy-v744',3,((2.,2.),(2.,2.)),probe_batch_size=1)
    action,diag=bamcp_search(spec,(0.,)*4,0,3,simulations=128,seed=744)
    assert action in __import__('aether_v6.arena',fromlist=['legal_actions']).legal_actions(spec,0)
    assert diag['root_visits']==128
    assert diag['expanded_nodes']>1
    assert diag['max_tree_depth']<=3
