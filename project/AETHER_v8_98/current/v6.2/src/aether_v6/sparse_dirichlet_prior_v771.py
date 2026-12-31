"""Sparse-Dirichlet multinomial prior (Friedman & Singer, 1999), v7.71.

A support-size hyperprior P(K=k) is required. The Guez et al. (2013) main
paper identifies this prior family but does not publish the exact P(K) used
in their benchmark implementation. Therefore callers must supply it; this
module does not silently invent an author setting.
"""
from __future__ import annotations
import math, random
from typing import Mapping, Sequence


def _validate_prior(n_categories: int, alpha: float, support_size_prior: Mapping[int,float]):
    if isinstance(n_categories, bool) or not isinstance(n_categories, int) or n_categories < 1:
        raise ValueError("n_categories must be positive")
    if not math.isfinite(alpha) or alpha <= 0: raise ValueError("alpha must be positive")
    if not support_size_prior: raise ValueError("support_size_prior is required")
    p = {}
    for k, w in support_size_prior.items():
        if isinstance(k, bool) or not isinstance(k, int) or not 1 <= k <= n_categories:
            raise ValueError("support sizes must lie in [1,n_categories]")
        if not math.isfinite(w) or w < 0: raise ValueError("prior weights must be finite and nonnegative")
        p[k] = float(w)
    z = math.fsum(p.values())
    if z <= 0: raise ValueError("support-size prior must have positive mass")
    return {k:v/z for k,v in p.items() if v > 0}


def _log_choose(n: int, k: int) -> float:
    if k < 0 or k > n: return -math.inf
    return math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1)


def posterior_support_size_probs(counts: Sequence[int], *, alpha: float,
                                 support_size_prior: Mapping[int,float]) -> dict[int,float]:
    """Exact P(K=k|counts) after marginalizing uniformly sampled supports."""
    if not counts or any(isinstance(x,bool) or not isinstance(x,int) or x < 0 for x in counts):
        raise ValueError("counts must be nonempty nonnegative integers")
    n = len(counts); prior = _validate_prior(n, alpha, support_size_prior)
    observed = [x for x in counts if x > 0]
    k0, total = len(observed), sum(counts)
    if k0 == 0:
        return prior.copy()
    common = math.fsum(math.lgamma(alpha+x)-math.lgamma(alpha) for x in observed)
    logs = {}
    for k, pk in prior.items():
        if k < k0: continue
        # Uniform prior over all size-k subsets; marginalize subsets containing
        # every observed category and choose the remaining unseen categories.
        log_subset = _log_choose(n-k0, k-k0) - _log_choose(n, k)
        log_dm = math.lgamma(k*alpha)-math.lgamma(k*alpha+total)+common
        logs[k] = math.log(pk) + log_subset + log_dm
    if not logs: raise ValueError("observed distinct outcomes exceed prior support sizes")
    m = max(logs.values()); weights = {k: math.exp(v-m) for k,v in logs.items()}
    z = math.fsum(weights.values())
    return {k:v/z for k,v in weights.items()}


def sparse_dirichlet_predictive(counts: Sequence[int], *, alpha: float,
                                support_size_prior: Mapping[int,float]) -> tuple[float,...]:
    """Exact one-step predictive probabilities under Sparse-Dir(alpha)."""
    probs_k = posterior_support_size_probs(counts, alpha=alpha, support_size_prior=support_size_prior)
    n, k0, total = len(counts), sum(x > 0 for x in counts), sum(counts)
    result = [0.0] * n
    for k, pk in probs_k.items():
        denom = k*alpha + total
        for i, count in enumerate(counts):
            if count > 0:
                result[i] += pk * (alpha+count)/denom
            elif n > k0:
                result[i] += pk * ((k-k0)/(n-k0)) * alpha/denom
    z = math.fsum(result)
    return tuple(x/z for x in result)


def sample_sparse_dirichlet_row(counts: Sequence[int], *, alpha: float,
                                 support_size_prior: Mapping[int,float], seed: int) -> tuple[float,...]:
    """Draw support then a Dirichlet row from the exact posterior mixture."""
    if isinstance(seed,bool) or not isinstance(seed,int) or seed < 0: raise ValueError("seed must be nonnegative integer")
    pk = posterior_support_size_probs(counts, alpha=alpha, support_size_prior=support_size_prior)
    rng = random.Random(seed); sizes = sorted(pk)
    k = rng.choices(sizes, weights=[pk[x] for x in sizes], k=1)[0]
    observed = [i for i,x in enumerate(counts) if x > 0]
    unseen = [i for i,x in enumerate(counts) if x == 0]
    chosen = observed + (rng.sample(unseen, k-len(observed)) if k > len(observed) else [])
    gammas = [rng.gammavariate(alpha+counts[i], 1.0) for i in chosen]
    z = math.fsum(gammas)
    out = [0.0] * len(counts)
    for i, g in zip(chosen, gammas): out[i] = g/z
    return tuple(out)


def sample_strens_restricted_sparse_row(counts: Sequence[int], *, seed: int,
                                         alpha: float = 1.0) -> tuple[float,...]:
    """Sample Strens (2000) restricted sparse-support hypothesis.

    Let z_min be the number of distinct observed successors. Restrict support
    size to min(N, z_min+1), keep all observed successors, choose the one
    additional successor uniformly from unseen categories, then sample a
    uniform-simplex Dirichlet(alpha=1 by default) over that support. This is
    Strens' stated regularization, not asserted to be the exact Guez C++ setup.
    """
    if not counts or any(isinstance(x,bool) or not isinstance(x,int) or x < 0 for x in counts):
        raise ValueError("counts must be nonempty nonnegative integers")
    if isinstance(seed,bool) or not isinstance(seed,int) or seed < 0: raise ValueError("seed must be nonnegative integer")
    if not math.isfinite(alpha) or alpha <= 0: raise ValueError("alpha must be positive")
    n=len(counts); observed=[i for i,x in enumerate(counts) if x>0]
    unseen=[i for i,x in enumerate(counts) if x==0]
    support=list(observed)
    if unseen and len(support)<n:
        support.append(random.Random(seed).choice(unseen))
    rng=random.Random(seed ^ 0x5A17)
    draws=[rng.gammavariate(alpha+counts[i],1.0) for i in support]
    total=math.fsum(draws); out=[0.0]*n
    for i,x in zip(support,draws): out[i]=x/total
    return tuple(out)
