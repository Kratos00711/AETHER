"""G4 v2 equal tuning-opportunity audit on fresh development roots."""
from __future__ import annotations
import json,random,hashlib,time,statistics,sys
from functools import lru_cache
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.triage_b.arena_deep_v3 import make_branching_graph_spec,initial_state,transition,depth_limited_expectimax_policy,b1_greedy_policy
from src.triage_b.posterior_sampling_v3 import posterior_sampled_rollout_policy_at_state,stable_state_seed
from src.triage_b.allocator_v2 import payoff_range_horizon
spec=make_branching_graph_spec('g4-parity',(2,3,3),5,3,1.0)
manifest=json.loads((ROOT/'configs/trackB/development_seed_roots.json').read_text())
roots=[r['seed'] for r in manifest['roots'] if r.get('status')=='available' and r.get('purpose')=='G4 v2 tuning/evaluation parity audit']
if len(roots)!=32: raise RuntimeError(f'expected 32 fresh G4 roots, got {len(roots)}')
tune_roots=roots[:16]; eval_roots=roots[16:]

def seed_for(root,tag): return int.from_bytes(hashlib.sha256(f'{root}|{tag}'.encode()).digest()[:8],'big')
def draw_theta(root):
 rng=random.Random(seed_for(root,'latent-theta'))
 return tuple(rng.betavariate(a,b) for a,b in spec.priors)
def policy_for(method,config,root):
 if method=='B1': return b1_greedy_policy(spec)
 if method=='expectimax': return depth_limited_expectimax_policy(spec,int(config))
 if method=='posterior_rollout':
  b=int(config); ps=seed_for(root,f'posterior-rollout-{b}')
  return lambda state,t: posterior_sampled_rollout_policy_at_state(spec,state,t,b,(ps ^ stable_state_seed(state,t)) & ((1<<63)-1))
 raise ValueError(method)
def exact_value(policy,theta):
 @lru_cache(None)
 def rec(state,t):
  if t<=0:return 0.0
  a=policy(state,t)
  if a is None:return 0.0
  c=a.index if a.kind=='probe' else spec.projects[a.index].context
  p=theta[c]
  s0,r0=transition(spec,state,a,0);s1,r1=transition(spec,state,a,1)
  return (1-p)*(r0+rec(s0,t-1))+p*(r1+rec(s1,t-1))
 return rec(initial_state(spec),spec.horizon)
configs={'B1':[None],'expectimax':[1,2,3],'posterior_rollout':[8,16,32]}
start=time.perf_counter(); scores={m:{str(c):[] for c in cs} for m,cs in configs.items()}; timings={m:0.0 for m in configs}
for m,cs in configs.items():
 t0=time.perf_counter()
 for c in cs:
  for root in tune_roots:
   theta=draw_theta(root); pol=policy_for(m,c,root); v=exact_value(pol,theta)/payoff_range_horizon(spec)
   scores[m][str(c)].append(v)
 timings[m]=time.perf_counter()-t0
 if timings[m]>120: raise RuntimeError(f'{m} exceeded predeclared 120s tuning cap')
# select on tuning roots only
selected={m:max(cs,key=lambda c:statistics.mean(scores[m][str(c)])) for m,cs in configs.items()}
# independent held-out evaluation, same latent roots and exact conditional policy values
heldout={m:[] for m in configs}
for root in eval_roots:
 theta=draw_theta(root)
 for m in configs:
  c=selected[m]
  pol=policy_for(m,c,root)
  heldout[m].append(exact_value(pol,theta)/payoff_range_horizon(spec))
# Fixed equal split is an allocator policy and oracle is not a competitor; they are audited separately.
res={'classification':'development_only_G4_v2_tuning_parity','gate':'G4','design':{'instance':'8-project layered DAG (2,3,3), H=5, 3 contexts','tuning_roots':16,'heldout_roots':16,'candidate_configs':{'B1':['fixed exact posterior-mean greedy'],'expectimax':[1,2,3],'posterior_rollout':[8,16,32]},'same_tuning_roots':True,'same_heldout_roots':True,'metric':'exact conditional expected policy return divided by payoff_range*horizon','selection':'maximum mean normalized conditional return on tuning roots only','tuning_wall_cap_seconds_per_method':120,'no_confirmatory_roots':True},'tuning_seconds':timings,'tuning_means':{m:{c:statistics.mean(v) for c,v in d.items()} for m,d in scores.items()},'selected_configs':selected,'heldout_means':{m:statistics.mean(v) for m,v in heldout.items()},'heldout_root_values':heldout,'wall_seconds':time.perf_counter()-start,'parity_result':'PASS for restricted implemented core set only','full_G4_result':'NOT PASSED: source-defined BMPS, dynamic VOC, canonical IDS, and independent BAMCP remain excluded and disclosed'}
out=ROOT/'results/trackB/dev/g4_tuning_parity_v2.json';out.write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
