"""Posterior-sampled full-trajectory planner for stateful Arena-Deep v2."""
from __future__ import annotations
import random
import math
from functools import lru_cache
from .arena_deep_stateful import StatefulSpec, Action, State, Counts, legal_actions, transition, b1_action


def known_theta_action(spec:StatefulSpec,counts:Counts,invested:int,remaining:int,theta:tuple[float,...])->Action:
    """Exact finite-horizon action under a planner-private fixed theta draw."""
    @lru_cache(None)
    def value(c,m,r):
        if r==0:return 0.
        best=-float('inf')
        for a in legal_actions(spec,m):
            if a.kind=='invest':
                ns,re=transition(spec,(c,m),a,0); q=re+value(ns[0],ns[1],r-1)
            else:
                p=theta[a.context]; q=0.
                for y,py in ((1,p),(0,1-p)):
                    ns,re=transition(spec,(c,m),a,y); q+=py*(re+value(ns[0],ns[1],r-1))
            best=max(best,q)
        return best
    vals={}
    for a in legal_actions(spec,invested):
        if a.kind=='invest':
            ns,re=transition(spec,(counts,invested),a,0); q=re+value(ns[0],ns[1],remaining-1)
        else:
            p=theta[a.context]; q=0.
            for y,py in ((1,p),(0,1-p)):
                ns,re=transition(spec,(counts,invested),a,y); q+=py*(re+value(ns[0],ns[1],remaining-1))
        vals[a]=q
    return max(vals,key=lambda a:(vals[a],a.kind,a.context))


def sample_posterior_theta(spec,counts,rng):
    return tuple(rng.betavariate(spec.priors[i][0]+counts[2*i],
                                 spec.priors[i][1]+counts[2*i+1])
                 for i in range(len(spec.priors)))


def estimate_root_action_value(spec:StatefulSpec,counts:Counts,invested:int,remaining:int,
                               root_action:Action,*,trajectories:int,seed:int)->dict:
    if trajectories<2 or remaining<1: raise ValueError('trajectories>=2 and remaining>=1 required')
    master=random.Random(seed); returns=[]
    for _ in range(trajectories):
        rng=random.Random(master.getrandbits(64)); c=tuple(counts); mask=invested
        theta_world=sample_posterior_theta(spec,c,rng)
        action=root_action; total=0.
        for t in range(remaining):
            i=action.context
            y=int(rng.random()<theta_world[i]) if action.kind in ('probe','harvest') else 0
            ns,re=transition(spec,(c,mask),action,y); c,mask=ns; total+=re
            if t+1<remaining:
                theta_tilde=sample_posterior_theta(spec,c,rng)
                action=known_theta_action(spec,c,mask,remaining-t-1,theta_tilde)
        returns.append(total)
    mean=sum(returns)/len(returns)
    var=sum((x-mean)**2 for x in returns)/(len(returns)-1)
    return {'mean':mean,'variance':var,'n':len(returns)}


def posterior_sampled_action(spec,counts,invested,remaining,*,trajectories_per_action:int,seed:int)->Action:
    acts=legal_actions(spec,invested); vals={}
    for a in acts:
        vals[a]=estimate_root_action_value(spec,counts,invested,remaining,a,
                    trajectories=trajectories_per_action,seed=seed)['mean']
    return max(vals,key=lambda a:(vals[a],a.kind,a.context))


def rollout_posterior_sampled(spec:StatefulSpec,seed:int,*,trajectories_per_action:int=64)->dict:
    from .arena_deep_stateful import StatefulArena
    env=StatefulArena(spec,seed); pseed=seed ^ 0x9E3779B97F4A7C15
    while env.t<spec.horizon:
        rem=spec.horizon-env.t
        a=posterior_sampled_action(spec,env.counts,env.invested,rem,
                 trajectories_per_action=trajectories_per_action,
                 seed=pseed+env.t*1000003)
        env.step(a)
    return {'reward':env.total_reward,'history':env.history,'counts':env.counts,'invested':env.invested}


def root_sampled_mcts_action(spec:StatefulSpec,counts:Counts,invested:int,remaining:int,*,
                             simulations:int,seed:int,exploration:float=1.0)->Action:
    """Root-sampled posterior MCTS over the Bayes-adaptive information state.

    One latent theta is sampled per simulation from the current posterior and held
    fixed for that simulated trajectory. Tree nodes are keyed by observable
    posterior counts, investment mask, and remaining horizon. UCB selects actions;
    unexpanded continuations use the posterior-mean B1 rollout. No environment
    latent parameter is accessible to the planner.
    """
    if simulations < 1 or remaining < 1 or exploration < 0:
        raise ValueError('simulations>=1, remaining>=1, exploration>=0 required')
    acts0=legal_actions(spec,invested)
    # Each information-state node stores per-action visit count and return sum.
    stats={}
    master=random.Random(seed)

    def rollout(c,mask,rem,theta,rng):
        total=0.0
        while rem>0:
            a=b1_action(spec,c,mask,rem)
            y=int(rng.random()<theta[a.context]) if a.kind in ('probe','harvest') else 0
            ns,re=transition(spec,(c,mask),a,y)
            c,mask=ns; total+=re; rem-=1
        return total

    for _ in range(simulations):
        rng=random.Random(master.getrandbits(64))
        theta=sample_posterior_theta(spec,counts,rng)
        c=tuple(counts); mask=invested; rem=remaining; path=[]; total=0.0
        while rem>0:
            key=(c,mask,rem)
            node=stats.setdefault(key,{a:[0,0.0] for a in legal_actions(spec,mask)})
            n_node=sum(v[0] for v in node.values())
            unvisited=[a for a,v in node.items() if v[0]==0]
            if unvisited:
                # Deterministic tie order avoids accidental dependence on dict hash.
                a=unvisited[0]
            else:
                logn=math.log(max(1,n_node))
                a=max(node,key=lambda x:(node[x][1]/node[x][0] + exploration*math.sqrt(logn/node[x][0]),x.kind,x.context))
            path.append((key,a,total))
            y=int(rng.random()<theta[a.context]) if a.kind in ('probe','harvest') else 0
            ns,re=transition(spec,(c,mask),a,y)
            c,mask=ns; total+=re; rem-=1
            if rem==0: break
            child=(c,mask,rem)
            if child not in stats:
                total+=rollout(c,mask,rem,theta,rng)
                break
        for key,a,prefix_reward in path:
            node=stats[key]; node[a][0]+=1; node[a][1]+=(total-prefix_reward)
    root=stats[(tuple(counts),invested,remaining)]
    return max(acts0,key=lambda a:(root[a][1]/root[a][0] if root[a][0] else -float('inf'),a.kind,a.context))
