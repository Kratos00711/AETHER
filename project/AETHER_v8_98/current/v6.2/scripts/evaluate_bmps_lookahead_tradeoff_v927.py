import json,time,statistics,sys
from pathlib import Path
import numpy as np
from aether_v6.bmps import exact_meta_dp
from aether_v6.bmps_bounded_lookahead_v926 import choose_bounded_lookahead_action
from aether_v6.bmps_horizon_aware_reference_v925 import choose_horizon_aware_reference_action
states=[
 {'name':'symmetric_2arm','alpha':[1,1],'beta':[1,1]},
 {'name':'imbalanced_3arm','alpha':[2,2,1],'beta':[1,2,3]},
 {'name':'clear_leader','alpha':[8,2],'beta':[2,8]},
 {'name':'close_3arm','alpha':[6,4,5],'beta':[5,5,4]},
 {'name':'sparse_counts','alpha':[1,3,2],'beta':[3,1,2]},
]
costs=[0.005,0.02,0.05]
horizons=[2,3,4,5,6]
depths=[1,2,3]
rows=[]
def policy_value(a,b,c,rem,d,cache):
 key=(tuple(a),tuple(b),rem,d)
 if key in cache:return cache[key]
 stop=max(x/(x+y) for x,y in zip(a,b))
 if rem<=0:cache[key]=stop;return stop
 act=choose_bounded_lookahead_action(a,b,c,rem,lookahead_depth=d)['action']
 if act is None: v=stop
 else:
  p=a[act]/(a[act]+b[act]); aa=list(a);bb=list(b);aa[act]+=1;bb[act]+=1
  v=-c+p*policy_value(aa,b,c,rem-1,d,cache)+(1-p)*policy_value(a,bb,c,rem-1,d,cache)
 cache[key]=v;return v
for si,s in enumerate(states):
 a=s['alpha'];b=s['beta']
 for c in costs:
  for h in horizons:
   t=time.perf_counter(); oracle=choose_horizon_aware_reference_action(a,b,c,h,max_states=500000); oracle_ms=(time.perf_counter()-t)*1000
   for d in depths:
    t=time.perf_counter(); cand=choose_bounded_lookahead_action(a,b,c,h,lookahead_depth=d,max_states=500000); decision_ms=(time.perf_counter()-t)*1000
    pv=policy_value(a,b,c,h,d,{})
    rows.append({'state':s['name'],'cost':c,'remaining':h,'depth':d,'oracle_action':oracle['action_label'],'candidate_action':cand['action_label'],'action_agreement':cand['action']==oracle['action'],'oracle_value':oracle['bellman_value'],'candidate_policy_value':pv,'policy_value_gap':oracle['bellman_value']-pv,'oracle_states':oracle['states_expanded'],'candidate_states':cand['states_expanded'],'oracle_decision_ms':oracle_ms,'candidate_decision_ms':decision_ms})
summary={}
for d in depths:
 rr=[x for x in rows if x['depth']==d]
 summary[str(d)]={'cells':len(rr),'action_agreements':sum(x['action_agreement'] for x in rr),'agreement_rate':sum(x['action_agreement'] for x in rr)/len(rr),'mean_policy_gap':statistics.mean(x['policy_value_gap'] for x in rr),'max_policy_gap':max(x['policy_value_gap'] for x in rr),'median_candidate_decision_ms':statistics.median(x['candidate_decision_ms'] for x in rr),'median_oracle_decision_ms':statistics.median(x['oracle_decision_ms'] for x in rr),'median_candidate_states':statistics.median(x['candidate_states'] for x in rr),'median_oracle_states':statistics.median(x['oracle_states'] for x in rr)}
res={'classification':'development_only_bounded_lookahead_oracle_grid','design':{'states':states,'costs':costs,'remaining_computations':horizons,'depths':depths,'cells_per_depth':len(states)*len(costs)*len(horizons),'total_rows':len(rows),'policy_value':'exact expectation under deterministic bounded-lookahead policy on Beta-Bernoulli posterior tree','seeded_simulation':False},'summary_by_depth':summary,'rows':rows,'limitations':['Small finite grid; not a confirmatory sample.','Exact policy values are for the specified Beta-Bernoulli metalevel task only.','Runtime is single-process local timing and not cross-machine performance evidence.','Python memoized state counts are not process RSS.','No general AETHER R_comp or EVPI+R_comp closure is claimed.']}
out=Path('publication/v9_27_bmps_lookahead_tradeoff');out.mkdir(parents=True,exist_ok=True)
(out/'V9_27_ORACLE_GRID.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps({'summary_by_depth':summary,'total_rows':len(rows)},indent=2))
