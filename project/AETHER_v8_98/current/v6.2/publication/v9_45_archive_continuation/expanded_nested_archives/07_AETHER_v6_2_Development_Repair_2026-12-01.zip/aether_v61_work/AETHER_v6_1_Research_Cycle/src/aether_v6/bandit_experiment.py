from __future__ import annotations
import hashlib
import numpy as np
from .bandit_baselines import select_action

def _u(seed,t,a):
    z=int.from_bytes(hashlib.blake2b(f'{seed}:{t}:{a}'.encode(),digest_size=8).digest(),'big')
    return (z+.5)/(2**64)

def run_bandit_episode(seed,method,*,arms=5,horizon=50,prior=(2.,2.),ids_samples=3000):
    root=np.random.default_rng(seed); theta=root.beta(prior[0],prior[1],size=arms)
    alpha=np.full(arms,prior[0],float); beta=np.full(arms,prior[1],float)
    policy_rng=np.random.default_rng(seed^0xBADC0DE); regret=0.; reward=0.; choices=[]
    for t in range(horizon):
        a=select_action(method,alpha,beta,rng=policy_rng,ids_samples=ids_samples,seed=(seed+t*104729)&0xffffffff)
        y=int(_u(seed,t,a)<theta[a]); alpha[a]+=y; beta[a]+=1-y
        regret+=float(theta.max()-theta[a]); reward+=y; choices.append(a)
    return {'seed':int(seed),'method':method,'regret':regret,'reward':reward,'choices':choices}

def run_bandit_pilot(seeds,methods=('greedy','thompson','kg','ids','vids'),**kwargs):
    return [run_bandit_episode(s,m,**kwargs) for s in seeds for m in methods]
