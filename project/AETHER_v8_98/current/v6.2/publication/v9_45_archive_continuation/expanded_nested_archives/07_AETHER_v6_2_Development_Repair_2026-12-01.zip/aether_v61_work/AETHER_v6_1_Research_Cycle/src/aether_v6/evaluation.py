"""Paired true-world evaluation harness for stateful Arena-Deep."""
from __future__ import annotations
import hashlib
import numpy as np
from .arena import StatefulSpec, transition, posterior_mean, b1_action, depth_d_expectimax_action, ExactStatefulDP
from .bamcp import bamcp_action

def _derive_seed(root_seed: int, stream: str, index: int = 0) -> int:
    """Domain-separated deterministic substream seed for a root cluster."""
    payload = f'AETHER-v6|{int(root_seed)}|{stream}|{int(index)}'.encode('utf-8')
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], 'big')


def _keyed_uniform(root_seed, t, context, kind, replicate=0):
    payload = f'AETHER-v6-observation|{int(root_seed)}|{int(t)}|{int(context)}|{kind}|{int(replicate)}'.encode()
    x = int.from_bytes(hashlib.blake2b(payload, digest_size=8).digest(), 'big')
    return (x + 0.5) / (2 ** 64)


def sample_true_theta(spec, root_seed):
    # The hidden world and planner receive disjoint, domain-separated streams.
    rng = np.random.default_rng(_derive_seed(root_seed, 'true-world'))
    return tuple(float(rng.beta(a, b)) for a, b in spec.priors)

def evaluate_episode(spec:StatefulSpec,root_seed:int,method:str,*,simulations=256,depth=2,exploration=1.4):
    theta=sample_true_theta(spec,root_seed)
    counts=(0,)*(2*len(spec.priors)); mask=0; total=0.
    dp=ExactStatefulDP(spec) if method=='exact_dp' else None
    for t in range(spec.horizon):
        rem=spec.horizon-t
        if method=='b1': a=b1_action(spec,counts,mask,rem)
        elif method=='expectimax': a=depth_d_expectimax_action(spec,counts,mask,rem,depth)
        elif method=='exact_dp': a=dp.best_action(counts,mask,rem)
        elif method=='bamcp': a=bamcp_action(spec,counts,mask,rem,simulations=simulations,
                                                          seed=_derive_seed(root_seed, 'planner-bamcp', t), exploration=exploration)
        else: raise ValueError(method)
        if a.kind == 'probe':
            y = sum(
                _keyed_uniform(root_seed, t, a.context, 'probe', replicate) < theta[a.context]
                for replicate in range(spec.probe_batch_size)
            )
        elif a.kind == 'harvest':
            y = int(_keyed_uniform(root_seed, t, a.context, 'harvest') < theta[a.context])
        else:
            y = 0
        (counts,mask),r=transition(spec,(counts,mask),a,int(y)); total+=r
    return total

def paired_evaluation(spec,seeds,methods=('b1','expectimax','bamcp','exact_dp'),**kwargs):
    rows=[]
    for seed in seeds:
        row={'seed':int(seed)}
        for m in methods: row[m]=evaluate_episode(spec,int(seed),m,**kwargs)
        rows.append(row)
    return rows

def _episode_worker(spec,seed,method,planner_kwargs):
    # All per-root work is deliberately inside this function so the parent
    # supervisor's deadline covers construction, planning, transitions, scoring.
    return evaluate_episode(spec,seed,method,**planner_kwargs)

def evaluate_episode_deadline(spec,root_seed,method,*,timeout_ms, fallback_reward=0.0,**planner_kwargs):
    from .deadline import run_with_deadline
    out=run_with_deadline(_episode_worker,spec,int(root_seed),method,planner_kwargs,
                          timeout_ms=timeout_ms)
    out['reward']=fallback_reward if out['timeout'] or out['error'] else out['result']
    out['fallback_used']=bool(out['timeout'] or out['error'])
    return out
