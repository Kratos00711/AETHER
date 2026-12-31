"""Stateful Arena-Deep v2: probe, invest, and harvest under Beta-Bernoulli beliefs.

This is a compact exact finite-horizon environment. Probe actions pay a cost and
reveal information; invest actions pay a cost and create delayed future value;
harvest actions yield a stochastic payoff and reveal the selected context.
The true Bernoulli parameters live only in the environment. Planners receive
posterior counts and the public state, never the latent parameters.
"""
from __future__ import annotations
from dataclasses import dataclass
from functools import lru_cache
from typing import NamedTuple
import math, random

class Action(NamedTuple):
    kind: str
    context: int

@dataclass(frozen=True)
class StatefulSpec:
    agent_id: str
    horizon: int
    priors: tuple[tuple[float,float], ...]
    stake: float = 1.0
    probe_cost: float = 0.02
    invest_cost: float = 0.10
    uninvested_success_reward: float = 0.20
    invested_success_reward: float = 1.00
    learning_rate: float = 1.0

    def __post_init__(self):
        if not self.agent_id or not isinstance(self.horizon,int) or isinstance(self.horizon,bool) or self.horizon < 1:
            raise ValueError('agent_id and positive integer horizon required')
        if len(self.priors) < 2:
            raise ValueError('at least two contexts required')
        if any(len(p)!=2 or any(not math.isfinite(x) or x<=0 for x in p) for p in self.priors):
            raise ValueError('each Beta prior must have positive finite alpha,beta')
        if not math.isfinite(self.stake) or self.stake<=0:
            raise ValueError('stake must be positive')
        if any(not math.isfinite(x) or x<0 for x in (self.probe_cost,self.invest_cost)):
            raise ValueError('costs must be finite and non-negative')
        if not (math.isfinite(self.uninvested_success_reward) and math.isfinite(self.invested_success_reward)):
            raise ValueError('rewards must be finite')
        if not math.isfinite(self.learning_rate) or not (0.0 < self.learning_rate <= 1.0):
            raise ValueError('learning_rate must lie in (0, 1]')

Counts = tuple[float,...] # (successes, failures) per context
State = tuple[Counts,int] # posterior counts, investment bitmask

def posterior_mean(spec: StatefulSpec, counts: Counts, i: int) -> float:
    a,b=spec.priors[i]; s,f=counts[2*i:2*i+2]
    return (a+s)/(a+b+s+f)

def legal_actions(spec: StatefulSpec, invested: int) -> tuple[Action,...]:
    out=[]
    for i in range(len(spec.priors)):
        out.append(Action('probe',i))
        if not (invested & (1<<i)):
            out.append(Action('invest',i))
        out.append(Action('harvest',i))
    return tuple(out)

def transition(spec: StatefulSpec, state: State, action: Action, success: int) -> tuple[State,float]:
    counts,mask=state; i=action.context
    if i not in range(len(spec.priors)) or success not in (0,1): raise ValueError('invalid transition')
    nxt=list(counts); reward=0.0
    if action.kind=='probe':
        reward=-spec.probe_cost*spec.stake
        nxt[2*i + (0 if success else 1)]+=spec.learning_rate
    elif action.kind=='invest':
        if mask & (1<<i): raise ValueError('context already invested')
        reward=-spec.invest_cost*spec.stake
        mask |= 1<<i
    elif action.kind=='harvest':
        reward=spec.stake*(spec.invested_success_reward if mask&(1<<i) else spec.uninvested_success_reward)*success
        nxt[2*i + (0 if success else 1)]+=spec.learning_rate
    else: raise ValueError('unknown action')
    return (tuple(nxt),mask),reward

class StatefulArena:
    def __init__(self,spec:StatefulSpec,seed:int,theta:tuple[float,...]|None=None):
        self.spec=spec; self.rng=random.Random(seed)
        if theta is None:
            self.theta=tuple(self.rng.betavariate(a,b) for a,b in spec.priors)
        else:
            if len(theta)!=len(spec.priors) or any(not 0<=x<=1 for x in theta): raise ValueError('invalid theta')
            self.theta=tuple(theta)
        self.reset()
    def reset(self):
        self.counts=(0,)*(2*len(self.spec.priors)); self.invested=0; self.t=0; self.total_reward=0.; self.history=[]
        return (self.counts,self.invested)
    def step(self,action:Action):
        if self.t>=self.spec.horizon: raise RuntimeError('episode complete')
        if action not in legal_actions(self.spec,self.invested): raise ValueError('illegal action')
        i=action.context
        success=int(self.rng.random()<self.theta[i]) if action.kind in ('probe','harvest') else 0
        state,reward=transition(self.spec,(self.counts,self.invested),action,success)
        self.counts,self.invested=state; self.t+=1; self.total_reward+=reward
        self.history.append((action,success,reward))
        return success,reward,self.t==self.spec.horizon

class ExactStatefulDP:
    def __init__(self,spec:StatefulSpec): self.spec=spec; self.k=len(spec.priors); self._v=lru_cache(None)(self._value)
    def _predictive(self,counts,i): return posterior_mean(self.spec,counts,i)
    def _value(self,counts,mask,rem):
        if rem==0:return 0.0
        best=-float('inf')
        for act in legal_actions(self.spec,mask):
            if act.kind=='invest':
                ns,r=transition(self.spec,(counts,mask),act,0)
                q=r+self._v(ns[0],ns[1],rem-1)
            else:
                p=self._predictive(counts,act.context); q=0.
                for y,py in ((1,p),(0,1-p)):
                    ns,r=transition(self.spec,(counts,mask),act,y)
                    q+=py*(r+self._v(ns[0],ns[1],rem-1))
            best=max(best,q)
        return best
    def value(self,counts=None,invested=0,remaining=None):
        c=(0,)*(2*self.k) if counts is None else tuple(counts)
        rem=self.spec.horizon-sum(c) if remaining is None else remaining
        # Investments do not add observations, so explicit remaining is required
        # after an episode has mixed probe/harvest and investment actions.
        if remaining is None: rem=self.spec.horizon
        return self._v(c,invested,rem)
    def action_values(self,counts,invested,remaining):
        vals={}
        for act in legal_actions(self.spec,invested):
            if act.kind=='invest':
                ns,r=transition(self.spec,(counts,invested),act,0); q=r+self._v(ns[0],ns[1],remaining-1)
            else:
                p=self._predictive(counts,act.context); q=0.
                for y,py in ((1,p),(0,1-p)):
                    ns,r=transition(self.spec,(counts,invested),act,y); q+=py*(r+self._v(ns[0],ns[1],remaining-1))
            vals[act]=q
        return vals
    def best_action(self,counts,invested,remaining):
        vals=self.action_values(counts,invested,remaining)
        return max(vals,key=lambda a:(vals[a],a.kind,a.context))
    def solve(self):
        counts=(0,)*(2*self.k); vals=self.action_values(counts,0,self.spec.horizon)
        return {'value':max(vals.values()),'root_action':max(vals,key=lambda a:(vals[a],a.kind,a.context)),
                'states':self._v.cache_info().currsize}

def b1_action(spec,counts,invested,remaining):
    # Exact one-step posterior-mean reward; deliberately ignores downstream state value.
    vals={}
    for act in legal_actions(spec,invested):
        if act.kind=='probe': vals[act]=-spec.probe_cost*spec.stake
        elif act.kind=='invest': vals[act]=-spec.invest_cost*spec.stake
        else: vals[act]=spec.stake*posterior_mean(spec,counts,act.context)*(spec.invested_success_reward if invested&(1<<act.context) else spec.uninvested_success_reward)
    return max(vals,key=lambda a:(vals[a],a.kind,a.context))

def depth_d_expectimax_action(spec,counts,invested,remaining,depth):
    k=len(spec.priors)
    @lru_cache(None)
    def leaf(c,m,r):
        if r==0:return 0.
        a=b1_action(spec,c,m,r)
        if a.kind=='invest':
            ns,re=transition(spec,(c,m),a,0); return re+leaf(ns[0],ns[1],r-1)
        p=posterior_mean(spec,c,a.context); out=0.
        for y,py in ((1,p),(0,1-p)):
            ns,re=transition(spec,(c,m),a,y); out+=py*(re+leaf(ns[0],ns[1],r-1))
        return out
    @lru_cache(None)
    def v(c,m,r,d):
        if r==0:return 0.
        if d==0:return leaf(c,m,r)
        best=-float('inf')
        for a in legal_actions(spec,m):
            if a.kind=='invest':
                ns,re=transition(spec,(c,m),a,0); q=re+v(ns[0],ns[1],r-1,d-1)
            else:
                p=posterior_mean(spec,c,a.context); q=0.
                for y,py in ((1,p),(0,1-p)):
                    ns,re=transition(spec,(c,m),a,y); q+=py*(re+v(ns[0],ns[1],r-1,d-1))
            best=max(best,q)
        return best
    vals={}
    for a in legal_actions(spec,invested):
        if a.kind=='invest':
            ns,re=transition(spec,(counts,invested),a,0); q=re+v(ns[0],ns[1],remaining-1,max(0,depth-1))
        else:
            p=posterior_mean(spec,counts,a.context); q=0.
            for y,py in ((1,p),(0,1-p)):
                ns,re=transition(spec,(counts,invested),a,y); q+=py*(re+v(ns[0],ns[1],remaining-1,max(0,depth-1)))
        vals[a]=q
    return max(vals,key=lambda a:(vals[a],a.kind,a.context))

def derive_agent_seed(root_seed:int,agent_id:str)->int:
    """Stable independent RNG substream key for an agent within a root cluster."""
    import hashlib
    return int(root_seed) ^ int.from_bytes(hashlib.sha256(agent_id.encode('utf-8')).digest()[:8],'big')
