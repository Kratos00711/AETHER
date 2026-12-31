from __future__ import annotations
import json, math, random, statistics, sys, time
from pathlib import Path
from scipy.stats import qmc, beta as beta_dist
ROOT=Path(__file__).resolve().parent; sys.path.insert(0,str(ROOT/'src'))
from triage_b.arena_deep_stateful import StatefulSpec,ExactStatefulDP,b1_action
from triage_b.stateful_exact_calibration import conditional_policy_value,known_theta_optimal_value,quadrature_policy_values
AGENTS=[StatefulSpec('g2-low',4,((1.,1.),(1.,1.)),.75,.02,.10,.20,1.,1.),StatefulSpec('g2-mid',6,((.7,.9),(1.2,.8)),1.,.025,.12,.20,1.1,1.)]
MS=[16,32,64,128,256,512,1024,2048,4096]; REPS=80
OUT=ROOT/'results/trackB/dev/g2_qmc_calibration_v3.json'; CP=ROOT/'results/trackB/dev/g2_qmc_calibration_v3_checkpoint.json'
def calc_rep(spec,M,rep,ai):
 seed=20261201+ai*1000000+M*1000+rep
 sampler=qmc.Sobol(d=2,scramble=True,seed=seed)
 u=sampler.random(M)
 ths=[(float(beta_dist.ppf(max(1e-12,min(1-1e-12,row[0])),*spec.priors[0])),float(beta_dist.ppf(max(1e-12,min(1-1e-12,row[1])),*spec.priors[1]))) for row in u]
 dp=ExactStatefulDP(spec); ba=lambda c,m,r:dp.best_action(c,m,r); b1=lambda c,m,r:b1_action(spec,c,m,r)
 sums={'V_BA':0.,'V_PI':0.,'V_B1':0.}
 for th in ths:
  sums['V_BA']+=conditional_policy_value(spec,th,ba)
  sums['V_PI']+=known_theta_optimal_value(spec,th)
  sums['V_B1']+=conditional_policy_value(spec,th,b1)
 vals={k:v/M for k,v in sums.items()}; vals['EVPI']=vals['V_PI']-vals['V_BA']; vals['R_comp']=vals['V_BA']-vals['V_B1']; vals['R_total']=vals['V_PI']-vals['V_B1']; vals['closure']=vals['R_total']-vals['EVPI']-vals['R_comp']
 return vals
def main():
 t0=time.time(); cp=json.loads(CP.read_text()) if CP.exists() else {'reps':{}}
 out={'classification':'development_only_G2_QMC_calibration_v3','estimator':'Scrambled Sobol quasi-Monte Carlo over the two-dimensional Beta prior; exact conditional trajectory expectation for each sampled theta; shared theta draws for BA, PI and B1 values.','M_grid':MS,'replications_per_M':REPS,'agents':[]}
 for ai,spec in enumerate(AGENTS):
  truth=quadrature_policy_values(spec,64); rows=[]
  for M in MS:
   vals=[]
   for rep in range(REPS):
    key=f'{ai}|{M}|{rep}'
    if key not in cp['reps']:
     cp['reps'][key]=calc_rep(spec,M,rep,ai)
     tmp=CP.with_suffix('.tmp');tmp.write_text(json.dumps(cp));tmp.replace(CP)
    vals.append(cp['reps'][key])
   refs={'V_BA':truth['V_BA'],'V_PI':truth['V_PI'],'EVPI':truth['EVPI'],'R_comp':truth['R_comp_B1'],'R_total':truth['R_total_B1']}; metrics={}
   for k,t in refs.items():
    es=[v[k]-t for v in vals]; metrics[k]={'bias':statistics.mean(es),'rmse':math.sqrt(statistics.mean(x*x for x in es)),'mae':statistics.mean(abs(x) for x in es),'empirical_sd':statistics.stdev([v[k] for v in vals])}
   cs=[v['closure'] for v in vals];metrics['closure']={'max_abs':max(abs(x) for x in cs),'rmse':math.sqrt(statistics.mean(x*x for x in cs))}
   rows.append({'M':M,'metrics':metrics})
  out['agents'].append({'agent':spec.agent_id,'horizon':spec.horizon,'quadrature64_reference':truth,'sobol_calibration':rows})
 out['wall_time_seconds']=time.time()-t0;out['limitations']=['Development-only.','Quadrature order 64 is a converged numerical reference on the tested instances, not an analytic certificate.','This calibrates exact conditional-policy estimators for BA, PI, EVPI and B1-relative R_comp; it is not a posterior-sampled finite-budget planner R_comp calibration.']
 OUT.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
