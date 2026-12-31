"""Independent finite-horizon Bayes-adaptive reference for tiny Arena cases.

This intentionally does not call arena.transition, beta_binomial_probabilities,
ExactStatefulDP, or BAMCP internals. It is an exponential-cost oracle for tiny
integer-count cases only, not a production planner.
"""
from __future__ import annotations
from functools import lru_cache
import math


def _beta_binomial_pmf(a: float, b: float, n: int, k: int) -> float:
    logp = (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n-k+1)
            + math.lgamma(a+k) + math.lgamma(b+n-k) - math.lgamma(a+b+n)
            - math.lgamma(a) - math.lgamma(b) + math.lgamma(a+b))
    return math.exp(logp)


def exact_bayes_adaptive_arena_reference(spec, counts, invested: int, remaining: int):
    """Return exact optimal value and root Q-values by independent enumeration."""
    if spec.learning_rate != 1.0:
        raise ValueError("reference requires static-parameter Bayesian learning_rate=1")
    if remaining < 0 or not isinstance(remaining, int):
        raise ValueError("remaining must be a nonnegative integer")
    c0 = tuple(counts)
    if len(c0) != 2 * len(spec.priors) or any(float(x) < 0 or not float(x).is_integer() for x in c0):
        raise ValueError("nonnegative integer success/failure counts required")
    if invested < 0 or invested >= (1 << len(spec.priors)):
        raise ValueError("invalid investment mask")

    def actions(mask):
        out=[]
        for i in range(len(spec.priors)):
            out.append(("probe", i))
            if not mask & (1 << i): out.append(("invest", i))
            out.append(("harvest", i))
        return tuple(out)

    def posterior(c, i):
        a,b=spec.priors[i]
        return a+c[2*i], b+c[2*i+1]

    @lru_cache(None)
    def value(c, mask, rem):
        if rem == 0: return 0.0
        q = action_values(c,mask,rem)
        return max(q.values())

    def action_values(c, mask, rem):
        q={}
        for kind,i in actions(mask):
            a,b=posterior(c,i)
            if kind == "invest":
                cc=list(c); reward=-spec.invest_cost*spec.stake
                q[(kind,i)] = reward + value(tuple(cc),mask | (1<<i),rem-1)
            elif kind == "harvest":
                p=a/(a+b); amount=spec.invested_success_reward if mask&(1<<i) else spec.uninvested_success_reward
                total=0.0
                for outcome,prob in ((1,p),(0,1-p)):
                    cc=list(c); cc[2*i+(0 if outcome else 1)] += 1
                    total += prob*(spec.stake*amount*outcome + value(tuple(cc),mask,rem-1))
                q[(kind,i)] = total
            else:
                total=0.0; n=spec.probe_batch_size
                for k in range(n+1):
                    prob=_beta_binomial_pmf(a,b,n,k)
                    cc=list(c); cc[2*i]+=k; cc[2*i+1]+=n-k
                    total += prob*(-spec.probe_cost*spec.stake + value(tuple(cc),mask,rem-1))
                q[(kind,i)] = total
        return q

    root_q = action_values(c0, invested, remaining) if remaining else {}
    best = max(root_q.values()) if root_q else 0.0
    return {"value": float(best), "action_values": root_q,
            "root_action": max(root_q, key=lambda x:(root_q[x],x[0],x[1])) if root_q else None,
            "states": value.cache_info().currsize}
