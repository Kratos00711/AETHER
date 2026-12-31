"""G2 development-only estimator calibration on exact two-context instances."""
from __future__ import annotations
import json, random, statistics, sys, math, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from triage_b.arena_deep_stateful import StatefulSpec, ExactStatefulDP, b1_action
from triage_b.stateful_exact_calibration import conditional_policy_value, known_theta_optimal_value, quadrature_policy_values
OUT=ROOT/'results/trackB/dev/g2_stateful_calibration.json'
AGENTS=[
 StatefulSpec('g2-low',4,((1.,1.),(1.,1.)),.75,.02,.10,.20,1.00,1.0),
 StatefulSpec('g2-mid',6,((.7,.9),(1.2,.8)),1.0,.025,.12,.20,1.10,1.0),
]
MS=[16,32,64,128,256]
REPS=100
BOOT=5000

def ba_policy(spec):
 dp=ExactStatefulDP(spec)
 return lambda c,m,r:dp.best_action(c,m,r)
def b1_policy(spec):
 return lambda c,m,r:b1_action(spec,c,m,r)
def one_estimate(spec,rng,M):
 # Shared theta draws are used for all values so closure is exact per replication.
 ths=[tuple(rng.betavariate(a,b) for a,b in spec.priors) for _ in range(M)]
 bp=ba_policy(spec); gp=b1_policy(spec)
 vba=statistics.mean(conditional_policy_value(spec,th,bp) for th in ths)
 vpi=statistics.mean(known_theta_optimal_value(spec,th) for th in ths)
 va=statistics.mean(conditional_policy_value(spec,th,gp) for th in ths)
 return {'V_BA':vba,'V_PI':vpi,'V_B1':va,'EVPI':vpi-vba,'R_comp':vba-va,'R_total':vpi-va}
def main():
 start=time.time(); allout=[]
 for ai,s in enumerate(AGENTS):
  q16=quadrature_policy_values(s,16); q32=quadrature_policy_values(s,32); q64=quadrature_policy_values(s,64)
  truth=q64
  rows=[]
  for M in MS:
   repvals=[]
   for rep in range(REPS):
    rng=random.Random(20261130+ai*100000+M*1000+rep)
    repvals.append(one_estimate(s,rng,M))
   metrics={}
   for name in ('V_BA','V_PI','V_B1','EVPI','R_comp','R_total'):
    errs=[x[name]-truth[{'V_B1':'V_B1','R_comp':'R_comp_B1','R_total':'R_total_B1'}.get(name,name)] for x in repvals]
    metrics[name]={'bias':statistics.mean(errs),'rmse':math.sqrt(statistics.mean(e*e for e in errs)),
      'mae':statistics.mean(abs(e) for e in errs)}
   closures=[x['R_total']-(x['EVPI']+x['R_comp']) for x in repvals]
   metrics['closure']={'max_abs':max(abs(x) for x in closures),'mean_abs':statistics.mean(abs(x) for x in closures)}
   rows.append({'M':M,'metrics':metrics})
  allout.append({'agent':s.agent_id,'horizon':s.horizon,'priors':s.priors,
   'quadrature':{'order16':q16,'order32':q32,'order64':q64,
    'VBA_dp_vs_quad64_abs':abs(q64['V_BA']-q64['exact_bayes_adaptive_dp']),
    'max_abs_order32_vs64':max(abs(q32[k]-q64[k]) for k in ('V_BA','V_PI','V_B1','EVPI','R_comp_B1','R_total_B1'))},
   'mc_calibration':rows})
 out={'classification':'development_only_G2_calibration','method':'Gauss-Jacobi tensor quadrature order 64 as deterministic reference; independent prior Monte Carlo replications for M in {16,32,64,128,256}; exact policy evaluation conditional on theta.',
  'replications_per_M':REPS,'agents':allout,'limitations':['Development-only; not the frozen G2 gate.','Quadrature order 64 is a numerical reference; convergence is checked against order 32 and 16, not a formal analytic certificate.','Current calibration covers two-context Beta-Bernoulli instances and the Bayes-adaptive, perfect-information, and B1 policy values; it does not yet calibrate the posterior-sampled planner at all computation budgets.'],
  'wall_time_seconds':time.time()-start}
 OUT.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
