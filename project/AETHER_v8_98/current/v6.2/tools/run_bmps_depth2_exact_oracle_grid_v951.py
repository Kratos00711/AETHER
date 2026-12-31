"""Deterministic development grid for depth-2 vs exact Beta-Bernoulli DP."""
from __future__ import annotations
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from aether_v6.bmps import exact_meta_dp
from aether_v6.bmps_bounded_lookahead_v926 import choose_bounded_lookahead_action
COSTS=(1e-4,10**(-3.5),1e-3,10**(-2.5),1e-2,10**(-1.5),1e-1)
REMAINING=(1,2,3,4,5,6)
def _states(k):
 return [
  {'name':'symmetric_beta11','alpha':[1]*k,'beta':[1]*k},
  {'name':'ordered_mixed_counts','alpha':[1+(i%3) for i in range(k)],'beta':[1+((k-1-i)%3) for i in range(k)]},
 ]
def _action_values(a,b,cost,remaining,max_states):
 stop=max(x/(x+y) for x,y in zip(a,b)); q=[stop]
 if remaining:
  for i in range(len(a)):
   p=a[i]/(a[i]+b[i]); aa=list(a);bb=list(b);aa[i]+=1;bb[i]+=1
   if remaining==1:
    v1=max(x/(x+y) for x,y in zip(aa,b));v0=max(x/(x+y) for x,y in zip(a,bb))
   else:
    v1=exact_meta_dp(aa,b,cost,horizon=remaining,max_states=max_states)['value']
    v0=exact_meta_dp(a,bb,cost,horizon=remaining,max_states=max_states)['value']
   q.append(-cost+p*v1+(1-p)*v0)
 return q

def run(out:Path):
 rows=[]
 for k in (4,5):
  for st in _states(k):
   a,b=st['alpha'],st['beta']
   for cost in COSTS:
    for rem in REMAINING:
     oracle=exact_meta_dp(a,b,cost,horizon=rem+1,max_states=250000)
     q=_action_values(a,b,cost,rem,250000)
     maxq=max(q);tol=1e-12;opt=[i-1 for i,x in enumerate(q) if maxq-x<=tol]
     cand=choose_bounded_lookahead_action(a,b,cost,rem,lookahead_depth=2,max_states=250000)
     ai=-1 if cand['action'] is None else int(cand['action'])
     rows.append({'arms':k,'state':st['name'],'alpha':a,'beta':b,'cost':cost,'remaining_computations':rem,'candidate_action':ai,'oracle_action':-1 if oracle['optimal_action'] is None else int(oracle['optimal_action']),'candidate_in_oracle_optimal_set':ai in opt,'exact_action_regret':maxq-q[ai+1],'oracle_tie_optimal_actions':opt,'oracle_value':oracle['value'],'candidate_truncated_value':cand['bounded_value'],'states_expanded':oracle['states']})
 out.mkdir(parents=True,exist_ok=True)
 result={'schema':'aether.bmps-depth2-exact-oracle-grid.v951','classification':'deterministic_synthetic_development_only_not_confirmatory','seed_generation':'none; fixed posterior states','oracle':'same-repository exact_meta_dp; not an independent implementation','candidate':'bounded Bellman lookahead depth 2; posterior-best-arm mean truncation','design':{'arms':[4,5],'states_per_arm_count':2,'costs':list(COSTS),'remaining_computations':list(REMAINING),'rows':len(rows),'max_states':250000},'summary':{},'rows':rows,'limitations':['short finite horizons only; not h=25 protocol-wide validation','small predetermined state grid','same-repository oracle','no source or superiority inference']}
 for k in (4,5):
  rr=[r for r in rows if r['arms']==k]; regrets=[r['exact_action_regret'] for r in rr]
  result['summary'][str(k)]={'n':len(rr),'oracle_action_agreement':sum(r['candidate_action']==r['oracle_action'] for r in rr)/len(rr),'within_optimal_set':sum(r['candidate_in_oracle_optimal_set'] for r in rr)/len(rr),'positive_regret_cells':sum(x>1e-12 for x in regrets),'mean_regret':sum(regrets)/len(regrets),'max_regret':max(regrets)}
 (out/'EXACT_ORACLE_GRID_RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
 return result
if __name__=='__main__':
 out=Path(__file__).resolve().parents[1]/'publication'/'development_oracle_checks'/'v951_depth2_k4_k5_short_horizon'
 r=run(out);print(json.dumps({'rows':r['design']['rows'],'summary':r['summary']},indent=2))
