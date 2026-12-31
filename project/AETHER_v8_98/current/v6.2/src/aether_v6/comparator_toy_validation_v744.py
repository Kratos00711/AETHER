"""Independent tiny-instance comparator references (v7.44).

These references intentionally use separate recursion/integration expressions
from the production implementations. They validate restricted toy cases only.
"""
from __future__ import annotations
from functools import lru_cache
import math
import numpy as np
from scipy.integrate import quad
from scipy.special import ndtr


def beta_bernoulli_kg_reference(alpha, beta):
    a=np.asarray(alpha,dtype=float); b=np.asarray(beta,dtype=float)
    if a.ndim!=1 or a.size==0 or b.shape!=a.shape or np.any(a<=0) or np.any(b<=0):
        raise ValueError('positive matching Beta vectors required')
    means=a/(a+b); baseline=float(np.max(means)); out=[]
    for arm in range(a.size):
        p=float(means[arm])
        after_success=means.copy(); after_failure=means.copy()
        after_success[arm]=(a[arm]+1)/(a[arm]+b[arm]+1)
        after_failure[arm]=a[arm]/(a[arm]+b[arm]+1)
        out.append(p*float(after_success.max())+(1-p)*float(after_failure.max())-baseline)
    return np.asarray(out)


def tiny_meta_value_reference(alpha, beta, cost, computations):
    """Brute-force Bellman recursion for independent Beta-Bernoulli sampling.

    ``computations`` is the maximum number of paid observations before stop.
    Terminal utility is the best posterior mean; observation costs are paid.
    """
    aa=tuple(int(x) for x in alpha); bb=tuple(int(x) for x in beta)
    if len(aa)==0 or len(aa)!=len(bb) or any(x<1 for x in aa+bb):
        raise ValueError('positive integer Beta parameters required')
    if cost<0 or computations<0: raise ValueError('invalid cost or horizon')
    @lru_cache(None)
    def recurse(a,b,h):
        stop=max(x/(x+y) for x,y in zip(a,b))
        if h==0: return stop
        best=stop
        for arm in range(len(a)):
            p=a[arm]/(a[arm]+b[arm])
            ap=list(a); bp=list(b); ap[arm]+=1
            success=recurse(tuple(ap),b,h-1)
            ap[arm]-=1; bp[arm]+=1
            failure=recurse(a,tuple(bp),h-1)
            best=max(best,-cost+p*success+(1-p)*failure)
        return best
    return float(recurse(aa,bb,int(computations)))


def expected_max_two_normals_reference(mu, var):
    """Independent CDF identity for E[max(X1,X2)] with independent normals."""
    m=np.asarray(mu,float); v=np.asarray(var,float)
    if m.shape!=(2,) or v.shape!=(2,) or np.any(v<=0): raise ValueError('two positive-variance normals required')
    delta=float(m[0]-m[1]); scale=math.sqrt(float(v.sum()))
    # E[max(X,Y)] = m1 Phi(d) + m2 Phi(-d) + s phi(d).
    d=delta/scale
    phi=math.exp(-0.5*d*d)/math.sqrt(2*math.pi)
    return float(m[0]*ndtr(d)+m[1]*ndtr(-d)+scale*phi)


def static_two_leaf_voc_reference(mu, var, noise, leaf):
    """One-step static VOC for a two-leaf root, via independent quadrature."""
    mu=np.asarray(mu,float); var=np.asarray(var,float)
    if mu.shape!=(2,) or var.shape!=(2,) or np.any(var<=0) or noise<=0 or leaf not in (0,1):
        raise ValueError('invalid two-leaf Gaussian toy problem')
    base=float(max(mu)); other=1-leaf
    post_var=var[leaf]*noise/(var[leaf]+noise)
    post_sd=math.sqrt(var[leaf]-post_var)
    gain=var[leaf]/(var[leaf]+noise)
    def integrand(z):
        post_mu=mu[leaf]+gain*math.sqrt(var[leaf]+noise)*z
        return max(post_mu,mu[other])*math.exp(-0.5*z*z)/math.sqrt(2*math.pi)
    val,err=quad(integrand,-10,10,epsabs=1e-10,epsrel=1e-10,limit=300)
    if err>1e-7: raise ArithmeticError('toy VOC quadrature did not converge')
    return float(val-base)
