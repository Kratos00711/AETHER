"""Exact small-instance policy values and deterministic Beta-prior quadrature.

Used only for Track B G2 development calibration. Requires SciPy for Gauss-Jacobi
quadrature. The environment's Beta-Bernoulli posterior update must use learning_rate=1.
"""
from __future__ import annotations
from functools import lru_cache
from typing import Callable
from scipy.special import roots_jacobi
from .arena_deep_stateful import (
    StatefulSpec, Action, Counts, legal_actions, transition, posterior_mean,
    ExactStatefulDP, b1_action,
)

Policy = Callable[[Counts, int, int], Action]

def conditional_policy_value(spec: StatefulSpec, theta: tuple[float,...], policy: Policy) -> float:
    """Exact expected return of a deterministic history-dependent policy at fixed theta."""
    k=len(spec.priors)
    @lru_cache(None)
    def value(counts: Counts, mask: int, remaining: int) -> float:
        if remaining==0: return 0.0
        action=policy(counts,mask,remaining)
        if action not in legal_actions(spec,mask): raise ValueError('policy returned illegal action')
        if action.kind=='invest':
            nxt,reward=transition(spec,(counts,mask),action,0)
            return reward+value(nxt[0],nxt[1],remaining-1)
        p=theta[action.context]
        total=0.0
        for y,py in ((1,p),(0,1-p)):
            nxt,reward=transition(spec,(counts,mask),action,y)
            total += py*(reward+value(nxt[0],nxt[1],remaining-1))
        return total
    return value((0,)*(2*k),0,spec.horizon)

def known_theta_optimal_value(spec: StatefulSpec, theta: tuple[float,...]) -> float:
    """Exact finite-horizon value when theta is known before the first action."""
    k=len(spec.priors)
    @lru_cache(None)
    def value(counts: Counts, mask: int, remaining: int) -> float:
        if remaining==0:return 0.0
        best=-float('inf')
        for action in legal_actions(spec,mask):
            if action.kind=='invest':
                nxt,reward=transition(spec,(counts,mask),action,0)
                q=reward+value(nxt[0],nxt[1],remaining-1)
            else:
                p=theta[action.context]; q=0.0
                for y,py in ((1,p),(0,1-p)):
                    nxt,reward=transition(spec,(counts,mask),action,y)
                    q += py*(reward+value(nxt[0],nxt[1],remaining-1))
            best=max(best,q)
        return best
    return value((0,)*(2*k),0,spec.horizon)

def quadrature_policy_values(spec: StatefulSpec, order: int=32) -> dict:
    """Integrate V_BA policy, V_PI and B1 values over independent Beta priors."""
    if any(abs(spec.learning_rate-1.0)>1e-12 for _ in [0]):
        raise ValueError('exact Beta-Bernoulli quadrature requires learning_rate=1.0')
    k=len(spec.priors)
    if k!=2: raise NotImplementedError('current tensor quadrature supports exactly two contexts')
    nodes=[]; weights=[]
    for a,b in spec.priors:
        x,w=roots_jacobi(order,b-1.0,a-1.0)
        nodes.append(tuple((float(z)+1.0)/2.0 for z in x))
        sw=sum(float(q) for q in w)
        weights.append(tuple(float(q)/sw for q in w))
    ba=ExactStatefulDP(spec)
    def ba_policy(c,m,r): return ba.best_action(c,m,r)
    def myopic_policy(c,m,r): return b1_action(spec,c,m,r)
    sums={'V_BA':0.0,'V_PI':0.0,'V_B1':0.0}
    for i,t0 in enumerate(nodes[0]):
        for j,t1 in enumerate(nodes[1]):
            wt=weights[0][i]*weights[1][j]; theta=(t0,t1)
            sums['V_BA'] += wt*conditional_policy_value(spec,theta,ba_policy)
            sums['V_PI'] += wt*known_theta_optimal_value(spec,theta)
            sums['V_B1'] += wt*conditional_policy_value(spec,theta,myopic_policy)
    sums['EVPI']=sums['V_PI']-sums['V_BA']
    sums['R_comp_B1']=sums['V_BA']-sums['V_B1']
    sums['R_total_B1']=sums['V_PI']-sums['V_B1']
    sums['closure_error']=sums['R_total_B1']-(sums['EVPI']+sums['R_comp_B1'])
    sums['quadrature_order']=order
    sums['quadrature_nodes']=order**2
    sums['exact_bayes_adaptive_dp']=ba.value(remaining=spec.horizon)
    return sums
