"""Canonical Bayesian bandit comparators: IDS, variance-IDS, KG and references.

The implementation targets independent Beta-Bernoulli arms. Posterior integration
for IDS/V-IDS is Monte Carlo; KG is exact for the one-step terminal decision.
"""
from __future__ import annotations
import math
import numpy as np


def posterior_samples(alpha, beta, n=50000, seed=0):
    rng=np.random.default_rng(seed)
    a=np.asarray(alpha,float); b=np.asarray(beta,float)
    if a.ndim!=1 or b.shape!=a.shape or np.any(a<=0) or np.any(b<=0):
        raise ValueError('alpha and beta must be same-length positive vectors')
    return rng.beta(a,b,size=(n,len(a)))


def ids_statistics(alpha,beta,*,n_samples=50000,seed=0):
    th=posterior_samples(alpha,beta,n_samples,seed)
    opt=np.argmax(th,axis=1); k=th.shape[1]
    pstar=np.bincount(opt,minlength=k)/len(opt)
    best=th.max(axis=1).mean(); delta=best-th.mean(axis=0)
    info=np.zeros(k); vinfo=np.zeros(k)
    for a in range(k):
        # P(Y=1 | A*=j, action=a) from posterior draws; Y|theta ~ Bernoulli(theta_a).
        py=np.mean(th[:,a]); joint=np.zeros((k,2))
        for j in range(k):
            mask=(opt==j)
            if mask.any():
                joint[j,1]=th[mask,a].sum()/len(th)
                joint[j,0]=mask.sum()/len(th)-joint[j,1]
        for j in range(k):
            for y in (0,1):
                q=joint[j,y]
                marg=py if y else 1-py
                if q>0 and pstar[j]>0 and marg>0:
                    info[a]+=q*math.log(q/(pstar[j]*marg))
        # E[Y_a | A*=j] is the conditional success probability.  The
        # denominator is P(A*=j); summing both reward outcomes in the
        # numerator would simply recover P(A*=j) and incorrectly make every
        # conditional mean equal to one.
        cond_mean=np.divide(
            joint[:,1], pstar, out=np.zeros(k, dtype=float), where=pstar>0
        )
        # Variance over A* of E[Y_a | A*], the variance-based IDS
        # information proxy from Russo & Van Roy (2017).
        vinfo[a]=np.sum(pstar*(cond_mean-py)**2)
    return delta,info,vinfo,pstar


def _best_two_point_mix(delta, info, eps=1e-12):
    """Minimize (p·delta)^2/(p·info) over the simplex.

    For nonnegative per-action regret and information, an optimum is attained
    on a face with at most two actions. Each pair's one-dimensional objective
    is a ratio of a squared affine function to an affine function. Its only
    possible interior stationary point is evaluated analytically, alongside
    both endpoints. This avoids optimizer-tolerance and endpoint artefacts.

    A zero/zero ratio is defined as zero (no regret and no information);
    positive regret with zero information has infinite ratio.
    """
    d = np.asarray(delta, dtype=float)
    g = np.asarray(info, dtype=float)
    if d.ndim != 1 or g.shape != d.shape or d.size == 0:
        raise ValueError("delta and info must be nonempty matching vectors")
    if not np.all(np.isfinite(d)) or not np.all(np.isfinite(g)):
        raise ValueError("delta and info must be finite")
    if np.any(d < 0) or np.any(g < 0):
        raise ValueError("delta and info must be nonnegative")
    if not np.isfinite(eps) or eps <= 0:
        raise ValueError("eps must be finite and positive")

    k = d.size
    best_value = float("inf")
    best_p = np.zeros(k, dtype=float)

    def ratio(qd, qg):
        if qg > 0.0:
            return float(qd * qd / qg)
        return 0.0 if qd == 0.0 else float("inf")

    def consider(i, j, q):
        nonlocal best_value, best_p
        q = float(np.clip(q, 0.0, 1.0))
        dbar = q * d[i] + (1.0 - q) * d[j]
        gbar = q * g[i] + (1.0 - q) * g[j]
        value = ratio(dbar, gbar)
        if value < best_value:
            p = np.zeros(k, dtype=float)
            p[i] += q
            p[j] += 1.0 - q
            best_value, best_p = value, p

    for i in range(k):
        consider(i, i, 1.0)

    for i in range(k):
        for j in range(i + 1, k):
            # f(q) = (d_j + q(d_i-d_j))^2 /
            #        (g_j + q(g_i-g_j)).
            dd = d[i] - d[j]
            dg = g[i] - g[j]
            candidates = [0.0, 1.0]
            scale = max(1.0, abs(d[i]), abs(d[j]), abs(g[i]), abs(g[j]))
            if abs(dd) > eps * scale and abs(dg) > eps * scale:
                q_star = (dg * d[j] - 2.0 * dd * g[j]) / (dd * dg)
                if np.isfinite(q_star) and 0.0 < q_star < 1.0:
                    candidates.append(float(q_star))
            for q in candidates:
                consider(i, j, q)

    # If every action has positive regret and exactly zero information, every
    # feasible policy has an infinite ratio. Return a deterministic valid
    # distribution; callers should treat the associated ratio as infinite.
    if not np.isfinite(best_value):
        best_p[:] = 0.0
        best_p[0] = 1.0
    return best_p


def _mixture_information_ratio(probabilities, delta, info):
    """Evaluate (p·delta)^2/(p·info), including the 0/0 edge case."""
    p = np.asarray(probabilities, dtype=float)
    d = np.asarray(delta, dtype=float)
    g = np.asarray(info, dtype=float)
    numerator = float(np.dot(p, d))
    denominator = float(np.dot(p, g))
    if denominator > 0.0:
        return numerator * numerator / denominator
    return 0.0 if numerator == 0.0 else float("inf")


def ids_distribution(alpha,beta,*,n_samples=50000,seed=0,variance=False):
    d,g,v,_=ids_statistics(alpha,beta,n_samples=n_samples,seed=seed)
    p=_best_two_point_mix(d,v if variance else g)
    return p,{'delta':d,'information':g,'variance_information':v,
              'information_ratio':_mixture_information_ratio(p,d,g),
              'variance_ratio':_mixture_information_ratio(p,d,v)}


def kg_values(alpha,beta):
    """Exact one-step KG for independent Beta-Bernoulli arms.

    Returns the expected one-observation increase in terminal best posterior
    mean, E[max_i E(theta_i | Y_a)] - max_i E(theta_i). This is a myopic
    one-step lookahead index, not an exact finite-horizon multi-step planner.
    """
    a=np.asarray(alpha,float); b=np.asarray(beta,float)
    if a.ndim != 1 or b.shape != a.shape or a.size == 0:
        raise ValueError("alpha and beta must be nonempty matching 1D vectors")
    if not np.all(np.isfinite(a)) or not np.all(np.isfinite(b)):
        raise ValueError("alpha and beta must be finite")
    if np.any(a <= 0) or np.any(b <= 0):
        raise ValueError("Beta posterior parameters must be positive")
    mu=a/(a+b); base=float(mu.max()); out=[]
    for i in range(len(a)):
        p=a[i]/(a[i]+b[i])
        succ=mu.copy(); fail=mu.copy()
        succ[i]=(a[i]+1)/(a[i]+b[i]+1)
        fail[i]=a[i]/(a[i]+b[i]+1)
        out.append(p*succ.max()+(1-p)*fail.max()-base)
    return np.asarray(out)


def select_action(method,alpha,beta,*,rng=None,ids_samples=50000,seed=0):
    rng=np.random.default_rng(seed) if rng is None else rng
    a=np.asarray(alpha,float); b=np.asarray(beta,float); mu=a/(a+b)
    if method=='greedy': return int(np.argmax(mu))
    if method=='thompson': return int(np.argmax(rng.beta(a,b)))
    if method=='kg': return int(np.argmax(kg_values(a,b)))
    if method=='ids':
        p,_=ids_distribution(a,b,n_samples=ids_samples,seed=seed,variance=False)
        return int(rng.choice(len(a),p=p))
    if method=='vids':
        p,_=ids_distribution(a,b,n_samples=ids_samples,seed=seed,variance=True)
        return int(rng.choice(len(a),p=p))
    raise ValueError(f'unknown method {method}')
