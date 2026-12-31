"""Independent root-sampled BAMCP implementation for finite Beta-Bernoulli Arena-Deep.

One posterior model is sampled at the root of each simulation and held fixed
through that complete simulated episode. UCT traverses the Bayes-adaptive
history tree (sufficient statistic: posterior counts, investment mask, horizon).
A posterior-mean greedy rollout completes newly expanded branches. The true
world parameter is never passed to this planner.
"""
from __future__ import annotations
import math, random
from .arena import StatefulSpec, legal_actions, transition, b1_action


def _draw_model(spec:StatefulSpec,counts,rng):
    return tuple(rng.betavariate(spec.priors[i][0]+counts[2*i],
                                 spec.priors[i][1]+counts[2*i+1])
                 for i in range(len(spec.priors)))

def _simulate_action(spec,state,action,theta,rng):
    counts,mask=state; i=action.context
    y=int(rng.random()<theta[i]) if action.kind in ('probe','harvest') else 0
    return transition(spec,state,action,y)

def bamcp_action(spec:StatefulSpec,counts,invested:int,remaining:int,*,simulations:int,
                 seed:int,exploration:float=1.4):
    if simulations<1 or remaining<1 or exploration<0: raise ValueError('invalid BAMCP budget/settings')
    root=(tuple(counts),invested,remaining); rng=random.Random(seed)
    # Node action statistics: N(s,a), W(s,a). The node is a Bayes-adaptive
    # information state, not the hidden physical state alone.
    stats={}
    def rollout(state,rem,theta,rr):
        c,m=state; ret=0.0
        while rem>0:
            a=b1_action(spec,c,m,rem)
            (c,m),r=_simulate_action(spec,(c,m),a,theta,rr)
            ret+=r; rem-=1
        return ret
    for _ in range(simulations):
        rr=random.Random(rng.getrandbits(64))
        theta=_draw_model(spec,counts,rr)  # exactly one posterior model per simulation
        c,m,rem=root; path=[]; prefix=0.0
        while rem>0:
            state=(c,m,rem)
            acts=legal_actions(spec,m)
            node=stats.setdefault(state,{a:[0,0.0] for a in acts})
            visits=sum(v[0] for v in node.values())
            unvisited=[a for a in acts if node[a][0]==0]
            if unvisited:
                action=unvisited[0]
            else:
                logn=math.log(max(1,visits))
                action=max(acts,key=lambda a:(node[a][1]/node[a][0]+
                    exploration*math.sqrt(logn/node[a][0]),a.kind,a.context))
            path.append((state,action,prefix))
            (c,m),r=_simulate_action(spec,(c,m),action,theta,rr)
            prefix+=r; rem-=1
            if rem>0 and (c,m,rem) not in stats:
                prefix+=rollout((c,m),rem,theta,rr)
                rem=0
        for state,action,reward_before in path:
            rec=stats[state][action]; rec[0]+=1; rec[1]+=(prefix-reward_before)
    root_stats=stats[root]
    return max(legal_actions(spec,invested),key=lambda a:(
        root_stats[a][1]/root_stats[a][0] if root_stats[a][0] else -float('inf'),
        a.kind,a.context))
