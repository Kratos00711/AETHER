import json, math, random, statistics, time
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.triage_b.arena_deep_stateful import StatefulSpec, ExactStatefulDP
from src.triage_b.posterior_sampling_stateful import root_sampled_mcts_action

# Predeclared diagnostic: 6 heterogeneous agents, 12 development roots, equal total
# budget 6*16 simulations. Oracle uses exact per-agent marginal regret curves.
SPECS=[
 StatefulSpec('a0',4,((2,2),(2,2)),stake=.6,probe_cost=.01,invest_cost=.04,uninvested_success_reward=.25,invested_success_reward=.75),
 StatefulSpec('a1',6,((1,3),(3,1)),stake=.8,probe_cost=.02,invest_cost=.08,uninvested_success_reward=.2,invested_success_reward=1.0),
 StatefulSpec('a2',8,((2,5),(5,2)),stake=1.0,probe_cost=.04,invest_cost=.10,uninvested_success_reward=.2,invested_success_reward=1.2),
 StatefulSpec('a3',6,((4,2),(1,4)),stake=1.4,probe_cost=.03,invest_cost=.12,uninvested_success_reward=.3,invested_success_reward=1.3),
 StatefulSpec('a4',8,((1,1),(6,2)),stake=1.8,probe_cost=.05,invest_cost=.16,uninvested_success_reward=.2,invested_success_reward=1.5),
 StatefulSpec('a5',4,((5,1),(1,5)),stake=2.2,probe_cost=.08,invest_cost=.20,uninvested_success_reward=.25,invested_success_reward=1.7),
]
BUDGETS=[1,2,4,8,16]
roots=[14364491686297522498,13660453441268421287,17762998355564562918,4450072919360232501,5119819572075627224,16365487502901210856,9715773133554168547,9676603262605295350,10101358254690665460,6197515383914207417,4606145559458064457,10711758989269817258]

def regret_curve(spec,root):
 dp=ExactStatefulDP(spec); counts=(0,)*(2*len(spec.priors)); vals=dp.action_values(counts,0,spec.horizon); opt=max(vals.values())
 out=[]
 for m in BUDGETS:
  a=root_sampled_mcts_action(spec,counts,0,spec.horizon,simulations=m,seed=(root ^ (hash(spec.agent_id)&0xffffffff) ^ m),exploration=1.4)
  out.append(max(0.0,opt-vals[a]))
 # oracle is allowed exact marginal values; enforce monotone best-achieved envelope
 for i in range(1,len(out)): out[i]=min(out[i],out[i-1])
 return out

def alloc_oracle(curves,total_budget):
 # Start at 1 sim/agent; greedily buy the next measured budget increment with
 # highest exact marginal regret reduction per added simulation.
 idx=[0]*len(curves); spent=len(curves)
 while True:
  candidates=[]
  for i,c in enumerate(curves):
   if idx[i]+1<len(BUDGETS):
    cost=BUDGETS[idx[i]+1]-BUDGETS[idx[i]]
    gain=c[idx[i]]-c[idx[i]+1]
    if spent+cost<=total_budget: candidates.append((gain/cost,gain,-i,i,cost))
  if not candidates: break
  _,_,_,i,cost=max(candidates)
  idx[i]+=1; spent+=cost
 return idx,spent

start=time.time(); rows=[]
for ri,root in enumerate(roots):
 curves=[regret_curve(s,root) for s in SPECS]
 equal_idx=[4]*len(SPECS) # 16 each, 96 total
 oracle_idx,spent=alloc_oracle(curves,96)
 equal=sum(curves[i][equal_idx[i]] for i in range(len(SPECS)))/len(SPECS)
 oracle=sum(curves[i][oracle_idx[i]] for i in range(len(SPECS)))/len(SPECS)
 rows.append({'root':ri,'equal_regret':equal,'oracle_regret':oracle,'improvement':equal-oracle,'oracle_budgets':[BUDGETS[x] for x in oracle_idx],'simulations_spent':spent})
 print(f'{ri+1}/{len(roots)}',flush=True)
# Paired root bootstrap
rng=random.Random(778812)
d=[r['improvement'] for r in rows]; n=len(d); boots=[]
for _ in range(10000): boots.append(statistics.mean(d[rng.randrange(n)] for _ in range(n)))
boots.sort(); mean=statistics.mean(d)
res={'classification':'development_only_diagnostic','gate':'G3_headroom','design':'6 heterogeneous agents; 12 existing development roots; exact per-agent root-action regret curves at M=1,2,4,8,16; equal total budget 96 simulations; oracle marginal allocator uses exact marginal values; equal split uses 16 per agent','delta_head':0.01,'mean_improvement_equal_minus_oracle':mean,'paired_root_bootstrap_95_ci':[boots[249],boots[9749]],'fraction_roots_positive':sum(x>0 for x in d)/n,'roots':rows,'runtime_seconds':time.time()-start,'interpretation':'Oracle headroom diagnostic only. Root-action one-step regret curves do not establish full-episode allocator value or TB-H3/TB-H4; treat as a pilot, not a G3 pass.'}
out=ROOT/'results/trackB/dev/g3_headroom_pilot.json'; out.write_text(json.dumps(res,indent=2)); print(json.dumps({k:v for k,v in res.items() if k!='roots'},indent=2))
