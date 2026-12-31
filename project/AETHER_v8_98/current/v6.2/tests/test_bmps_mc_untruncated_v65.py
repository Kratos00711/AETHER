import numpy as np
from scipy.integrate import quad
from scipy.stats import beta as beta_dist

from aether_v6.bmps import (
    bmps_multi_features,
    bmps_multi_feature_diagnostics,
)


def exact_vpi_and_sub(alpha, beta):
    a=np.asarray(alpha,float); b=np.asarray(beta,float)
    means=a/(a+b); base=float(means.max())
    # E[max_i theta_i] = integral_0^1 (1 - product_i F_i(x)) dx.
    emax=quad(lambda x: 1.0-np.prod(beta_dist.cdf(x,a,b)),0,1,
              epsabs=1e-10,limit=300)[0]
    vpi=emax-base
    subs=[]
    for i in range(len(a)):
        other=max((means[j] for j in range(len(a)) if j!=i),default=0.)
        emax_sub=other + quad(lambda x: max(x-other,0.)*beta_dist.pdf(x,a[i],b[i]),
                              0,1,epsabs=1e-10,limit=300)[0]
        subs.append(emax_sub-base)
    return vpi,np.asarray(subs)


def test_nonuniform_beta_features_match_independent_quadrature():
    cases=[
        ([2.,5.],[3.,2.]),
        ([1.,3.,7.],[4.,2.,5.]),
        ([8.,2.,4.,3.],[2.,7.,5.,6.]),
        ([2.,6.,3.,8.,4.],[5.,3.,7.,2.,6.]),
    ]
    for j,(a,b) in enumerate(cases):
        vpi_true,sub_true=exact_vpi_and_sub(a,b)
        out=bmps_multi_feature_diagnostics(a,b,.01,mc_samples=500_000,seed=170+j)
        assert abs(out['vpi']-vpi_true) < 5*out['vpi_se'] + 2e-4
        assert np.all(np.abs(out['vpi_sub']-sub_true) < 5*out['vpi_sub_se'] + 2e-4)


def test_finite_sample_negative_vpi_is_not_clipped():
    # A valid MC realization can be negative although population VPI >= 0.
    # Returning zero would silently bias the feature upward.
    _,vpi,sub=bmps_multi_features([100.,100.],[100.,100.],.01,
                                  mc_samples=8,seed=60)
    assert vpi < 0
    assert np.all(sub >= 0)


def test_feature_diagnostics_report_mc_standard_errors():
    out=bmps_multi_feature_diagnostics([1.,2.,3.],[2.,1.,4.],.01,
                                       mc_samples=1000,seed=4)
    assert out['mc_samples']==1000 and out['seed']==4
    assert out['vpi_se']>0
    assert np.all(out['vpi_sub_se']>0)


def test_invalid_monte_carlo_sample_count_rejected():
    import pytest
    with pytest.raises(ValueError):
        bmps_multi_features([1.,1.],[1.,1.],.01,mc_samples=1)
    with pytest.raises(ValueError):
        bmps_multi_feature_diagnostics([1.,1.],[1.,1.],.01,mc_samples=0)
