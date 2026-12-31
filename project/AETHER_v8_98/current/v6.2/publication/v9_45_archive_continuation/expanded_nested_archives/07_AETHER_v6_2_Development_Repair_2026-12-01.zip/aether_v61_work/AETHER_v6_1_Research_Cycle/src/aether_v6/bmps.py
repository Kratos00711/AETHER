"""BMPS-faithful one-parameter Beta-Bernoulli metalevel benchmark.

Implements Callaway et al.'s feature-linear metalevel policy and direct policy
search over its constrained weights. The single-parameter prediction problem
has VPI_sub == VPI, as noted in the paper, so the duplicate feature is omitted.
This is a canonical benchmark implementation, not a claim of general-domain BMPS.
"""
from __future__ import annotations
import math
import numpy as np
from scipy.integrate import quad
from scipy.special import beta as beta_fn
from scipy.stats import beta as beta_dist, norm
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern, WhiteKernel, ConstantKernel


def terminal_value(alpha:float,beta:float)->float:
    p=alpha/(alpha+beta)
    return abs(2*p-1)

def vpi(alpha:float,beta:float)->float:
    z=quad(lambda x: abs(2*x-1)*beta_dist.pdf(x,alpha,beta),0,1,epsabs=1e-10,limit=200)[0]
    return max(0.0,z-terminal_value(alpha,beta))

def voi1(alpha:float,beta:float)->float:
    p=alpha/(alpha+beta); base=terminal_value(alpha,beta)
    after=p*terminal_value(alpha+1,beta)+(1-p)*terminal_value(alpha,beta+1)
    return max(0.0,after-base)

def bmps_features(alpha:float,beta:float,cost:float):
    return voi1(alpha,beta),vpi(alpha,beta),cost

def bmps_voc(alpha:float,beta:float,cost:float,weights:tuple[float,float],*,horizon:int=30):
    """w1*VOI1 + w2*VPI - w4*cost; w1+w2=1, w4 in [1,h]."""
    w1,w4=weights
    if not (0<=w1<=1 and 1<=w4<=horizon): raise ValueError('BMPS weight constraints violated')
    x,y,c=bmps_features(alpha,beta,cost)
    return w1*x+(1-w1)*y-w4*c

def run_episode(seed:int,weights:tuple[float,float],*,horizon:int=30,cost:float=.01,
                prior:tuple[float,float]=(1.,1.)):
    rng=np.random.default_rng(seed); theta=float(rng.beta(*prior)); a,b=prior; spent=0.; n=0
    while n<horizon and bmps_voc(a,b,cost,weights,horizon=horizon)>0:
        y=int(rng.random()<theta); a+=y; b+=1-y; spent+=cost; n+=1
    guess=int(a>=b)
    correct=1.0 if ((guess==1 and theta>=.5) or (guess==0 and theta<.5)) else -1.0
    # Metalevel reward is ±1 for the terminal prediction, minus computation costs.
    return correct-spent,n

def tune_bmps_bo(dev_seeds,*,horizon=30,cost=.01,iterations=30,seed=0):
    """Small GP expected-improvement BO over BMPS's two free weights."""
    rng=np.random.default_rng(seed); X=[]; y=[]
    def objective(w):
        return float(np.mean([run_episode(int(s),(float(w[0]),float(w[1])),horizon=horizon,cost=cost)[0] for s in dev_seeds]))
    # Initial space-filling design, then GP expected-improvement proposals.
    for _ in range(min(8,iterations)):
        x=np.array([rng.uniform(0,1),rng.uniform(1,horizon)])
        X.append(x); y.append(objective(x))
    for _ in range(max(0,iterations-len(X))):
        gp=GaussianProcessRegressor(kernel=ConstantKernel(1.0)*Matern(nu=2.5)+WhiteKernel(1e-5),
                                    normalize_y=True,random_state=seed,n_restarts_optimizer=1)
        gp.fit(np.asarray(X),np.asarray(y))
        cand=np.column_stack([rng.uniform(0,1,512),rng.uniform(1,horizon,512)])
        mu,sd=gp.predict(cand,return_std=True); best=max(y); z=(mu-best-1e-3)/np.maximum(sd,1e-12)
        ei=(mu-best-1e-3)*norm.cdf(z)+sd*norm.pdf(z)
        x=cand[int(np.argmax(ei))]; X.append(x); y.append(objective(x))
    i=int(np.argmax(y)); return {'weights':tuple(map(float,X[i])),'score':float(y[i]),
                                  'trials':len(X),'X':np.asarray(X).tolist(),'scores':y}

# ---------------------------------------------------------------------------
# Canonical multi-option Bernoulli metalevel probability model (Callaway et al.)

def bmps_multi_features(alpha,beta,cost:float,*,mc_samples=20000,seed=0):
    """Return VOI1_i, global VPI, and VPI_sub_i for independent Beta arms."""
    a=np.asarray(alpha,float); b=np.asarray(beta,float)
    if a.ndim!=1 or b.shape!=a.shape or np.any(a<=0) or np.any(b<=0):
        raise ValueError('positive matching Beta parameter vectors required')
    mu=a/(a+b); base=float(mu.max()); k=len(a)
    voi=np.zeros(k)
    for i in range(k):
        p=mu[i]; succ=mu.copy(); fail=mu.copy()
        succ[i]=(a[i]+1)/(a[i]+b[i]+1); fail[i]=a[i]/(a[i]+b[i]+1)
        voi[i]=p*succ.max()+(1-p)*fail.max()-base
    rng=np.random.default_rng(seed); draws=rng.beta(a,b,size=(mc_samples,k))
    vpi=float(np.maximum(draws.max(axis=1)-base,0).mean())
    vpisub=np.zeros(k)
    for i in range(k):
        other=float(np.max(np.delete(mu,i))) if k>1 else 0.0
        vpisub[i]=np.maximum(draws[:,i],other).mean()-base
    return voi,max(0.,vpi),np.maximum(vpisub,0.)

def bmps_multi_voc(alpha,beta,cost:float,weights,*,mc_samples=20000,seed=0,horizon=25):
    w1,w2,w3,w4=weights
    if min(w1,w2,w3)<0 or max(w1,w2,w3)>1 or abs(w1+w2+w3-1)>1e-8 or not 1<=w4<=horizon:
        raise ValueError('BMPS weights must satisfy simplex and [1,h] cost constraints')
    voi,vpi_all,vpi_sub=bmps_multi_features(alpha,beta,cost,mc_samples=mc_samples,seed=seed)
    return w1*voi+w2*vpi_all+w3*vpi_sub-w4*cost

def bmps_multi_action(alpha,beta,cost,weights,*,mc_samples=20000,seed=0,horizon=25):
    scores=bmps_multi_voc(alpha,beta,cost,weights,mc_samples=mc_samples,seed=seed,horizon=horizon)
    i=int(np.argmax(scores))
    return (i if scores[i]>0 else None),scores

def exact_meta_dp(alpha,beta,cost:float,horizon:int):
    """Exact backward induction for the Bernoulli metalevel probability model."""
    from functools import lru_cache
    a0=tuple(map(int,alpha)); b0=tuple(map(int,beta)); k=len(a0)
    @lru_cache(None)
    def value(a,b,rem):
        stop=max(ai/(ai+bi) for ai,bi in zip(a,b))
        if rem==0:return stop
        best=stop
        for i in range(k):
            p=a[i]/(a[i]+b[i]); aa=list(a); bb=list(b); aa[i]+=1
            q1=value(tuple(aa),b,rem-1); aa[i]-=1; bb[i]+=1
            q0=value(a,tuple(bb),rem-1)
            q=-cost+p*q1+(1-p)*q0
            best=max(best,q)
        return best
    return {'value':value(a0,b0,horizon),'states':value.cache_info().currsize}

def run_bmps_multi_episode(seed,weights,*,arms=3,horizon=12,cost=.02,mc_samples=4000):
    rng=np.random.default_rng(seed); theta=rng.beta(1.,1.,size=arms)
    alpha=np.ones(arms); beta=np.ones(arms); spent=0.; n=0
    while n<horizon:
        action,_=bmps_multi_action(alpha,beta,cost,weights,mc_samples=mc_samples,
                                   seed=(seed+n*7919)&0xffffffff,horizon=horizon)
        if action is None: break
        y=int(rng.random()<theta[action]); alpha[action]+=y; beta[action]+=1-y
        spent+=cost; n+=1
    chosen=int(np.argmax(alpha/(alpha+beta)))
    return float(theta[chosen]-spent),n,chosen

def tune_bmps_multi_bo(dev_seeds,*,arms=3,horizon=12,cost=.02,iterations=30,seed=0,mc_samples=3000):
    """GP-BO for canonical multi-option BMPS simplex weights and cost weight."""
    rng=np.random.default_rng(seed); X=[]; scores=[]
    def unpack(x):
        w1=float(x[0]); w2=float(x[1])*(1-w1); w3=1-w1-w2; return (w1,w2,w3,float(x[2]))
    def objective(x):
        w=unpack(x)
        return float(np.mean([run_bmps_multi_episode(int(s),w,arms=arms,horizon=horizon,
                    cost=cost,mc_samples=mc_samples)[0] for s in dev_seeds]))
    for _ in range(min(10,iterations)):
        x=np.array([rng.uniform(0,1),rng.uniform(0,1),rng.uniform(1,horizon)])
        X.append(x); scores.append(objective(x))
    for _ in range(max(0,iterations-len(X))):
        gp=GaussianProcessRegressor(kernel=ConstantKernel(1.0)*Matern(nu=2.5)+WhiteKernel(1e-5),
                                    normalize_y=True,random_state=seed,n_restarts_optimizer=1)
        gp.fit(np.asarray(X),np.asarray(scores))
        cand=np.column_stack([rng.uniform(0,1,512),rng.uniform(0,1,512),rng.uniform(1,horizon,512)])
        mu,sd=gp.predict(cand,return_std=True); z=(mu-max(scores)-1e-3)/np.maximum(sd,1e-12)
        ei=(mu-max(scores)-1e-3)*norm.cdf(z)+sd*norm.pdf(z)
        x=cand[int(np.argmax(ei))]; X.append(x); scores.append(objective(x))
    i=int(np.argmax(scores))
    return {'weights':unpack(X[i]),'score':float(scores[i]),'trials':len(X),
            'X':np.asarray(X).tolist(),'scores':scores}

def exact_meta_action(alpha,beta,cost:float,remaining:int):
    from functools import lru_cache
    a0=tuple(map(int,alpha)); b0=tuple(map(int,beta)); k=len(a0)
    @lru_cache(None)
    def val(a,b,rem):
        stop=max(ai/(ai+bi) for ai,bi in zip(a,b))
        if rem==0:return stop
        best=stop
        for i in range(k):
            p=a[i]/(a[i]+b[i]); aa=list(a); bb=list(b); aa[i]+=1
            q1=val(tuple(aa),b,rem-1); aa[i]-=1; bb[i]+=1
            q0=val(a,tuple(bb),rem-1)
            best=max(best,-cost+p*q1+(1-p)*q0)
        return best
    stop=max(ai/(ai+bi) for ai,bi in zip(a0,b0)); best=stop; best_action=None
    if remaining:
        for i in range(k):
            p=a0[i]/(a0[i]+b0[i]); aa=list(a0); bb=list(b0); aa[i]+=1
            q1=val(tuple(aa),b0,remaining-1); aa[i]-=1; bb[i]+=1
            q0=val(a0,tuple(bb),remaining-1); q=-cost+p*q1+(1-p)*q0
            if q>best: best=q; best_action=i
    return best_action,best

def run_meta_episode(seed,method,*,arms=3,horizon=12,cost=.02,weights=None,mc_samples=3000):
    rng=np.random.default_rng(seed); theta=rng.beta(1.,1.,size=arms)
    alpha=np.ones(arms); beta=np.ones(arms); spent=0.; n=0
    while n<horizon:
        if method=='bmps':
            if weights is None: raise ValueError('BMPS weights required')
            action,_=bmps_multi_action(alpha,beta,cost,weights,mc_samples=mc_samples,
                                       seed=(seed+n*7919)&0xffffffff,horizon=horizon)
        elif method=='meta_greedy':
            voi,_,_=bmps_multi_features(alpha,beta,cost,mc_samples=mc_samples,seed=seed+n)
            i=int(np.argmax(voi-cost)); action=i if voi[i]>cost else None
        elif method=='exact':
            action,_=exact_meta_action(alpha,beta,cost,horizon-n)
        elif method=='blinkered':
            action,_=blinkered_action(alpha,beta,cost,horizon-n)
        elif method=='full': action=int(n%arms)
        else: raise ValueError(method)
        if action is None: break
        y=int(rng.random()<theta[action]); alpha[action]+=y; beta[action]+=1-y
        spent+=cost; n+=1
    chosen=int(np.argmax(alpha/(alpha+beta)))
    return float(theta[chosen]-spent),n,chosen

def blinkered_action(alpha,beta,cost:float,remaining:int):
    """Hay et al. blinkered decomposition for independent Bernoulli options.

    For each option i, solve a subproblem that may only compute about i while
    all competing options retain their current posterior-mean values. Choose
    the best first computation across these independent subproblems or stop.
    """
    from functools import lru_cache
    a0=tuple(map(int,alpha)); b0=tuple(map(int,beta)); k=len(a0)
    stop=max(a/(a+b) for a,b in zip(a0,b0)); best=stop; chosen=None
    for i in range(k):
        other=max((a0[j]/(a0[j]+b0[j]) for j in range(k) if j!=i),default=0.)
        @lru_cache(None)
        def sub(ai,bi,rem):
            stop_i=max(other,ai/(ai+bi))
            if rem==0:return stop_i
            p=ai/(ai+bi)
            q=-cost+p*sub(ai+1,bi,rem-1)+(1-p)*sub(ai,bi+1,rem-1)
            return max(stop_i,q)
        p=a0[i]/(a0[i]+b0[i])
        q=-cost+p*sub(a0[i]+1,b0[i],remaining-1)+(1-p)*sub(a0[i],b0[i]+1,remaining-1)
        if q>best: best=q; chosen=i
    return chosen,best
