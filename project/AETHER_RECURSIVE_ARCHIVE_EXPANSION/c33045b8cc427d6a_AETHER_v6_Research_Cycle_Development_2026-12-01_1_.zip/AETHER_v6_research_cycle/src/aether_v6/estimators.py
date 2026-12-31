"""Monte Carlo estimators for one-step EVPI and computational regret."""
from __future__ import annotations
import numpy as np

def estimate_evpi(q_by_world):
    q=np.asarray(q_by_world,float)
    if q.ndim!=2 or q.shape[0]<2 or q.shape[1]<2 or not np.isfinite(q).all():
        raise ValueError('q_by_world must be finite [posterior_draws, actions] with >=2 each')
    return float(np.mean(np.max(q,axis=1))-np.max(np.mean(q,axis=0)))

def estimate_rcomp(q_by_world,selected_actions):
    q=np.asarray(q_by_world,float); a=np.asarray(selected_actions,int)
    if q.ndim!=2 or len(a)<1 or np.any(a<0) or np.any(a>=q.shape[1]):
        raise ValueError('invalid q samples or selected actions')
    if len(a)!=q.shape[0]:
        raise ValueError('one independently evaluated selected action per posterior world required')
    bayes=float(np.max(np.mean(q,axis=0)))
    achieved=float(np.mean(q[np.arange(len(a)),a]))
    return bayes-achieved

def estimate_total_regret(q_by_world,selected_actions):
    q=np.asarray(q_by_world,float); a=np.asarray(selected_actions,int)
    if len(a)!=q.shape[0]: raise ValueError('world/action rows must align')
    return float(np.mean(np.max(q,axis=1))-np.mean(q[np.arange(len(a)),a]))

def estimate_marginal_reduction(before:float,after_values,*,component:str):
    vals=np.asarray(after_values,float)
    if component not in ('evpi','rcomp') or vals.size<1 or not np.isfinite(vals).all():
        raise ValueError('invalid component or after-values')
    return float(before-vals.mean())
