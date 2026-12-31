#!/usr/bin/env python3
"""Development-only Double-loop smoke for BEB, SBOSS and BFS3 ports."""
from __future__ import annotations
import argparse,json,statistics,time,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from aether_v6.bayes_rl_double_loop_adapter_v775 import make_double_loop_posterior,true_double_loop_step
from aether_v6.bayes_rl_reference_baselines_v774 import BEBReferenceAgent,BEBConfig,SBOSSReferenceAgent,SBOSSConfig,BFS3FSSSReferenceAgent,BFS3Config
from aether_v6.bamcp_double_loop_planner_v766 import DoubleLoopBAMCPPlanner


def run(name,steps,seed):
    posterior=make_double_loop_posterior()
    if name=='bamcp': agent=DoubleLoopBAMCPPlanner(rollout_learning_rate=.1,gamma=.95,rollout_epsilon=.5,exploration_constant=3.0)
    elif name=='beb': agent=BEBReferenceAgent(posterior,BEBConfig(beta=2.0,gamma=.95))
    elif name=='sboss': agent=SBOSSReferenceAgent(posterior,SBOSSConfig(epsilon=.05,delta=1.0,gamma=.95,max_samples_per_row=256))
    elif name=='bfs3': agent=BFS3FSSSReferenceAgent(posterior,BFS3Config(K=8,C=2,depth=4,gamma=.95,max_fsss_nodes=5000))
    else: raise ValueError(name)
    state=0; rewards=[]; times=[]
    for t in range(steps):
        start=time.perf_counter()
        if name=='bamcp': action,diagnostics=agent.plan(state,simulations=10,seed=seed+t,max_depth=4)
        elif name=='beb': action=agent.plan(state)
        else: action=agent.plan(state,seed=seed+t)
        times.append(time.perf_counter()-start)
        nxt,reward=true_double_loop_step(state,action)
        if name=='bamcp': agent.observe_real_transition(state,action,nxt,reward)
        elif name=='beb': agent.observe(state,action,nxt,reward)
        else: agent.observe(state,action,nxt)
        state=nxt; rewards.append(reward)
    return {"algorithm":name,"steps":steps,"seed":seed,"undiscounted_return":sum(rewards),
      "mean_planning_seconds":statistics.mean(times),"p95_planning_seconds":sorted(times)[max(0,int(.95*len(times))-1)],
      "classification":"DEVELOPMENT_ONLY_NOT_CONFIRMATORY","last_diagnostics":getattr(agent,'diagnostics',getattr(agent,'last_diagnostics',diagnostics if name=='bamcp' else {}))}

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--steps',type=int,default=100); ap.add_argument('--seed',type=int,default=20261205); ap.add_argument('--output',type=Path); args=ap.parse_args()
    if not 1<=args.steps<=1000: raise SystemExit('--steps must be in [1,1000]')
    out={"classification":"DEVELOPMENT_ONLY_NOT_CONFIRMATORY","results":[run(n,args.steps,args.seed) for n in ('bamcp','beb','sboss','bfs3')]}
    payload=json.dumps(out,indent=2,sort_keys=True)+'\n'
    if args.output: args.output.write_text(payload,encoding='utf-8')
    print(payload,end='')
