"""Canonical Bayesian bandit comparators: IDS, variance-IDS, KG and references.

The implementation targets independent Beta-Bernoulli arms. Posterior integration
for IDS/V-IDS is Monte Carlo; KG is exact for the one-step terminal decision.
"""
from __future__ import annotations
import math
import numpy as np
from scipy.optimize import minimize_scalar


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
        cond=np.divide(joint.sum(axis=1),pstar,out=np.zeros(k),where=pstar>0)
        # conditional mean reward E[Y_a | A*=j]
        vinfo[a]=np.sum(pstar*(cond-py)**2)
    return delta,info,vinfo,pstar


def _best_two_point_mix(delta, info, eps=1e-12):
    k=len(delta); best=(float('inf'),None)
    def score(p):
        num=float(np.dot(p,delta))**2; den=float(np.dot(p,info))
        return num/max(den,eps)
    for i in range(k):
        p=np.zeros(k); p[i]=1
        val=score(p)
        if val<best[0]: best=(val,p)
    for i in range(k):
        for j in range(i+1,k):
            res=minimize_scalar(lambda x: score(np.eye(k)[i]*x+np.eye(k)[j]*(1-x)),bounds=(0,1),method='bounded')
            for x in (0.,1.,float(res.x)):
                p=np.eye(k)[i]*x+np.eye(k)[j]*(1-x); val=score(p)
                if val<best[0]: best=(val,p)
    return best[1]


def ids_distribution(alpha,beta,*,n_samples=50000,seed=0,variance=False):
    d,g,v,_=ids_statistics(alpha,beta,n_samples=n_samples,seed=seed)
    p=_best_two_point_mix(d,v if variance else g)
    return p,{'delta':d,'information':g,'variance_information':v,
              'information_ratio':float(np.dot(p,d)**2/max(np.dot(p,g),1e-12)),
              'variance_ratio':float(np.dot(p,d)**2/max(np.dot(p,v),1e-12))}


def kg_values(alpha,beta):
    """Exact one-step KG: expected best posterior mean after sampling each arm."""
    a=np.asarray(alpha,float); b=np.asarray(beta,float); mu=a/(a+b); base=mu.max(); out=[]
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
