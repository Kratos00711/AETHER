"""G3 v2: exact conditional-value oracle allocation on independent dev roots.

The oracle knows each root's latent context probabilities solely to allocate a
fixed total per-decision rollout budget across agents. Each agent's planner
still receives only public posterior state. Policy values are evaluated by
exact expectation over episode outcomes conditional on the latent world.
"""
from __future__ import annotations
import itertools, json, math, random, statistics, time, hashlib
from functools import lru_cache
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.triage_b.arena_deep_v3 import make_branching_graph_spec, initial_state, legal_actions, transition
from src.triage_b.posterior_sampling_v3 import posterior_sampled_rollout_policy_at_state, stable_state_seed
from src.triage_b.allocator_v2 import feasible_allocations, macro_normalized_return, oracle_allocation

# Gate v2 was recorded in gate_spec.md before execution.
BUDGETS=(8,16,32)
TOTAL=96
SPECS=[
 make_branching_graph_spec('g3-a0',(2,2),4,2,0.70),
 make_branching_graph_spec('g3-a1',(2,3),5,3,0.90),
 make_branching_graph_spec('g3-a2',(3,2),5,3,1.10),
 make_branching_graph_spec('g3-a3',(2,2,2),6,3,1.30),
 make_branching_graph_spec('g3-a4',(3,3),6,3,1.50),
 make_branching_graph_spec('g3-a5',(2,3,2),7,3,1.80),
]
# All 64 roots were marked available in the development manifest at launch.
manifest=json.loads((ROOT/'configs/trackB/development_seed_roots.json').read_text())
roots=[x['seed'] for x in manifest['roots'] if x.get('status')=='available']
if len(roots)<40: raise RuntimeError('insufficient unconsumed development roots')
# Deterministic per-root/agent theta draws, independent streams.
def stream_seed(root, agent, replicate):
 s=f'{root}|{agent}|{replicate}'.encode(); return int.from_bytes(hashlib.sha256(s).digest()[:8],'big')
def theta_draw(spec, root, rep):
 rng=random.Random(stream_seed(root,spec.agent_id,rep))
 return tuple(rng.betavariate(a,b) for a,b in spec.priors)

def exact_policy_value(spec, theta, budget, policy_seed):
 # Public-state planner decisions are deterministic for a fixed seed and state.
 action_cache={}
 @lru_cache(None)
 def value(state,t):
  if t<=0:return 0.0
  key=(state,t)
  if key not in action_cache:
   action_cache[key]=posterior_sampled_rollout_policy_at_state(
    spec,state,t,budget,(policy_seed ^ stable_state_seed(state,t)) & ((1<<63)-1))
  a=action_cache[key]
  if a is None:return 0.0
  c=a.index if a.kind=='probe' else spec.projects[a.index].context
  p=theta[c]
  s0,r0=transition(spec,state,a,0); s1,r1=transition(spec,state,a,1)
  return (1-p)*(r0+value(s0,t-1))+p*(r1+value(s1,t-1))
 return value(initial_state(spec),spec.horizon),len(action_cache)

# Precompute all feasible allocations exactly totaling 96, one of 8/16/32 per agent.
allocations=feasible_allocations(BUDGETS,len(SPECS),TOTAL)
if not allocations: raise RuntimeError('no feasible allocations')
print('allocations',len(allocations),'roots',len(roots),flush=True)
start=time.perf_counter(); rows=[]
checkpoint=ROOT/'results/trackB/dev/g3_exact_oracle_v2_checkpoint.json'
if checkpoint.exists():
 try: rows=json.loads(checkpoint.read_text()).get('roots',[])
 except Exception: rows=[]
completed={r['root_seed'] for r in rows}
# For each independent root and four latent-world replicates, evaluate the exact
# conditional expected return for each agent and each candidate budget.
for ri,root in enumerate(roots):
 if root in completed: continue
 rep_rows=[]
 for rep in range(2):
  theta_by_agent=[]; vals_by_agent=[]; states_count=[]
  for ai,spec in enumerate(SPECS):
   theta=theta_draw(spec,root,rep); theta_by_agent.append(theta)
   bvals=[]; nstates=[]
   ps=stream_seed(root,spec.agent_id,rep+1000)
   for b in BUDGETS:
    v,n=exact_policy_value(spec,theta,b,ps); bvals.append(v); nstates.append(n)
   vals_by_agent.append(bvals); states_count.append(nstates)
  # Equal split and privileged root-wise oracle maximize sum of normalized returns.
  equal_idx=[BUDGETS.index(16)]*len(SPECS)
  def score(alloc):
   return macro_normalized_return(vals_by_agent,alloc,SPECS)
  equal_score=score((16,)*len(SPECS))
  best_alloc=oracle_allocation(vals_by_agent,SPECS,BUDGETS,TOTAL)
  oracle_score=score(best_alloc)
  rep_rows.append({'replicate':rep,'equal_score':equal_score,'oracle_score':oracle_score,
                   'improvement':oracle_score-equal_score,'oracle_allocation':list(best_alloc),
                   'agent_values_by_budget':vals_by_agent,'states_evaluated':states_count})
 # Cluster at independent root: average nested latent draws.
 rows.append({'root_index':ri,'root_seed':root,'replicate_mean_improvement':statistics.mean(x['improvement'] for x in rep_rows),
              'replicates':rep_rows})
 checkpoint.write_text(json.dumps({'roots':rows},indent=2))
 print(f'root {ri+1}/{len(roots)} mean={rows[-1]["replicate_mean_improvement"]:.6f}',flush=True)

# Paired cluster bootstrap; roots are the independent units.
d=[r['replicate_mean_improvement'] for r in rows]; n=len(d); rng=random.Random(20261130); boots=[]
for _ in range(10000): boots.append(statistics.mean(d[rng.randrange(n)] for _ in range(n)))
boots.sort(); mean=statistics.mean(d); se=statistics.stdev(d)/math.sqrt(n)
ci=[boots[int(.025*10000)],boots[int(.975*10000)-1]]
res={'classification':'development_only_G3_v2_exact_conditional_oracle','gate':'G3','design':{'agents':len(SPECS),'agent_specs':[{'agent_id':s.agent_id,'horizon':s.horizon,'layers':[sum(1 for p in s.projects if p.project_id.startswith(f'L{l}')) for l in range(1+max(int(p.project_id[1]) for p in s.projects))],'stake':s.stake,'contexts':len(s.priors)} for s in SPECS], 'candidate_per_decision_rollouts':list(BUDGETS),'total_rollout_budget':TOTAL,'feasible_allocations':len(allocations),'independent_development_roots':n,'nested_latent_worlds_per_root':2,'policy_value':'exact conditional expectation over episode outcomes for fixed public-state posterior-sampled planner; planner receives no theta','oracle':'root-wise allocation maximizing exact conditional normalized policy return, knows latent theta only for budget allocation','equal':'16 rollouts per decision per agent','statistic':'paired root-cluster bootstrap 10,000 replicates; nested worlds averaged within root'},'delta_head':0.01,'mean_normalized_regret_reduction':mean,'ci95':ci,'se_root_clustered':se,'positive_roots':sum(x>0 for x in d),'fraction_positive_roots':sum(x>0 for x in d)/n,'roots':rows,'wall_seconds':time.perf_counter()-start,'pass':bool(mean>=0.01 and ci[0]>0),'limitations':['development-only; not confirmatory','oracle is a privileged upper-bound allocation diagnostic, not a deployable allocator','latent-world replications are nested within independent root clusters','normalization uses each agent payoff_range times horizon, with per-step max project success reward and min probe cost']}
out=ROOT/'results/trackB/dev/g3_exact_oracle_v2.json'; out.write_text(json.dumps(res,indent=2))
print(json.dumps({k:v for k,v in res.items() if k!='roots'},indent=2))
