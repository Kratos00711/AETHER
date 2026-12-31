from __future__ import annotations
import json,math,random,statistics,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'src'))
from triage_b.arena_deep_stateful import StatefulSpec,ExactStatefulDP,b1_action
from triage_b.stateful_exact_calibration import conditional_policy_value,known_theta_optimal_value,quadrature_policy_values
AGENTS=[StatefulSpec('g2-low',4,((1.,1.),(1.,1.)),.75,.02,.10,.20,1.,1.),StatefulSpec('g2-mid',6,((.7,.9),(1.2,.8)),1.,.025,.12,.20,1.1,1.)]
M=256;REPS=100;OUT=ROOT/'results/trackB/dev/g2_gate_v3.json';CP=ROOT/'results/trackB/dev/g2_gate_v3_checkpoint.json'
def main():
 t0=time.time();cp=json.loads(CP.read_text()) if CP.exists() else {'reps':{}};out={'classification':'development_gate_G2_v3','M':M,'replications':REPS,'tolerance_rmse_upper95_reward_units':0.11,'quadrature_convergence_tolerance':5e-4,'exact_closure_tolerance':1e-10,'agents':[]}
 for ai,s in enumerate(AGENTS):
  truth=quadrature_policy_values(s,64); dp=ExactStatefulDP(s);ba=lambda c,m,r:dp.best_action(c,m,r);b1=lambda c,m,r:b1_action(s,c,m,r)
  for rep in range(REPS):
   key=f'{s.agent_id}|{rep}'
   if key not in cp['reps']:
    rng=random.Random(20261204+ai*100000+rep);ths=[tuple(rng.betavariate(a,b) for a,b in s.priors) for _ in range(M)]
    vals={'V_BA':0.,'V_PI':0.,'V_B1':0.}
    for th in ths:
     vals['V_BA']+=conditional_policy_value(s,th,ba);vals['V_PI']+=known_theta_optimal_value(s,th);vals['V_B1']+=conditional_policy_value(s,th,b1)
    for k in vals:vals[k]/=M
    vals.update({'EVPI':vals['V_PI']-vals['V_BA'],'R_comp':vals['V_BA']-vals['V_B1'],'R_total':vals['V_PI']-vals['V_B1']})
    vals['closure']=vals['R_total']-vals['EVPI']-vals['R_comp'];cp['reps'][key]=vals
    tmp=CP.with_suffix('.tmp');tmp.write_text(json.dumps(cp));tmp.replace(CP)
  vals=[cp['reps'][f'{s.agent_id}|{r}'] for r in range(REPS)]
  refs={'V_BA':truth['V_BA'],'V_PI':truth['V_PI'],'EVPI':truth['EVPI'],'R_comp':truth['R_comp_B1']};metrics={};rng=random.Random(20261203+ai)
  for nm,target in refs.items():
   e=[v[nm]-target for v in vals];rmse=math.sqrt(sum(x*x for x in e)/REPS);boot=[]
   for _ in range(10000):
    sm=[e[rng.randrange(REPS)] for __ in range(REPS)];boot.append(math.sqrt(sum(x*x for x in sm)/REPS))
   boot.sort();metrics[nm]={'bias':statistics.mean(e),'rmse':rmse,'rmse_upper95_bootstrap':boot[9499],'mae':statistics.mean(abs(x) for x in e)}
  cl=[v['closure'] for v in vals]
  q32=quadrature_policy_values(s,32);q64=truth
  qdiff=max(abs(q32[k]-q64[k]) for k in ('V_BA','V_PI','EVPI','R_comp_B1','R_total_B1'))
  out['agents'].append({'agent':s.agent_id,'horizon':s.horizon,'quadrature64':truth,'quadrature32_vs64_max_abs':qdiff,'metrics':metrics,'closure_max_abs':max(abs(x) for x in cl),'closure_rmse':math.sqrt(sum(x*x for x in cl)/REPS)})
 out['wall_time_seconds']=time.time()-t0
 out['G2_pass']=all(max(v['rmse_upper95_bootstrap'] for v in a['metrics'].values())<=out['tolerance_rmse_upper95_reward_units'] and a['quadrature32_vs64_max_abs']<=out['quadrature_convergence_tolerance'] and a['closure_max_abs']<=out['exact_closure_tolerance'] for a in out['agents'])
 out['limitations']=['Development-only gate check; not confirmatory.','Estimator computes exact conditional full-trajectory policy values at posterior draws, then estimates prior expectations by Monte Carlo. It is not a noisy one-step reward estimator.','R_comp is for B1 as the declared finite-computation policy; posterior-sampled planner-specific R_comp is not calibrated because G1 did not establish a viable planner.','Quadrature order 64 is a numerical reference supported by order convergence and exact DP checks, not a formal analytic certificate.']
 OUT.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
