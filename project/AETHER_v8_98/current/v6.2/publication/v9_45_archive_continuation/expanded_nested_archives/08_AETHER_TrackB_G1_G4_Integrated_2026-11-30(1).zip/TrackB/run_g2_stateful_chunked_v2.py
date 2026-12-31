"""Resumable Track B G2 development calibration with per-quadrature-node checkpoints."""
from __future__ import annotations
import json, math, random, statistics, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from triage_b.arena_deep_stateful import StatefulSpec, ExactStatefulDP, b1_action
from triage_b.stateful_exact_calibration import conditional_policy_value, known_theta_optimal_value
from scipy.special import roots_jacobi

OUT=ROOT/'results/trackB/dev/g2_stateful_calibration_v2.json'
CP=ROOT/'results/trackB/dev/g2_stateful_calibration_v2_checkpoint.json'
AGENTS=[
 StatefulSpec('g2-low',4,((1.,1.),(1.,1.)),.75,.02,.10,.20,1.00,1.0),
 StatefulSpec('g2-mid',6,((.7,.9),(1.2,.8)),1.0,.025,.12,.20,1.10,1.0),
]
MS=[16,32,64,128,256]
REPS=100
ORDERS=[16,32,64]

def save(cp):
 tmp=CP.with_suffix('.tmp'); tmp.write_text(json.dumps(cp)); tmp.replace(CP)

def grid(order, priors):
 nodes=[]; weights=[]
 for a,b in priors:
  x,w=roots_jacobi(order,b-1.,a-1.)
  nodes.append([(float(z)+1.)/2. for z in x])
  sw=sum(float(q) for q in w); weights.append([float(q)/sw for q in w])
 return nodes,weights

def main():
 t0=time.time()
 cp=json.loads(CP.read_text()) if CP.exists() else {'classification':'development_only_G2_v2_checkpoint','quadrature_nodes':{},'mc_reps':{}}
 save(cp)
 quad={}
 for ag in AGENTS:
  dp=ExactStatefulDP(ag)
  def ba(c,m,r): return dp.best_action(c,m,r)
  def my(c,m,r): return b1_action(ag,c,m,r)
  for order in ORDERS:
   nodes,weights=grid(order,ag.priors)
   keyprefix=f'{ag.agent_id}|{order}|'
   for i,x in enumerate(nodes[0]):
    for j,y in enumerate(nodes[1]):
     key=keyprefix+f'{i}|{j}'
     if key not in cp['quadrature_nodes']:
      theta=(x,y)
      cp['quadrature_nodes'][key]={
       'V_BA':conditional_policy_value(ag,theta,ba),
       'V_PI':known_theta_optimal_value(ag,theta),
       'V_B1':conditional_policy_value(ag,theta,my)
      }
      save(cp)
   sums={'V_BA':0.,'V_PI':0.,'V_B1':0.}
   for i in range(order):
    for j in range(order):
     v=cp['quadrature_nodes'][keyprefix+f'{i}|{j}']; w=weights[0][i]*weights[1][j]
     for nm in sums:sums[nm]+=w*v[nm]
   sums.update({'EVPI':sums['V_PI']-sums['V_BA'],'R_comp_B1':sums['V_BA']-sums['V_B1'],
                'R_total_B1':sums['V_PI']-sums['V_B1'],'quadrature_order':order,'quadrature_nodes':order**2})
   sums['closure_error']=sums['R_total_B1']-(sums['EVPI']+sums['R_comp_B1'])
   quad[(ag.agent_id,order)]=sums
   cp.setdefault('quadrature_summaries',{})[f'{ag.agent_id}|{order}']=sums; save(cp)
 # MC replications use deterministic seeds and exact quadrature-64 as reference.
 agents_out=[]
 for ai,ag in enumerate(AGENTS):
  truth=quad[(ag.agent_id,64)]
  dp=ExactStatefulDP(ag)
  def ba(c,m,r):return dp.best_action(c,m,r)
  def my(c,m,r):return b1_action(ag,c,m,r)
  rows=[]
  for M in MS:
   reps=[]
   for rep in range(REPS):
    key=f'{ag.agent_id}|M{M}|{rep}'
    if key not in cp['mc_reps']:
     rng=random.Random(20261130+ai*100000+M*1000+rep)
     ths=[tuple(rng.betavariate(a,b) for a,b in ag.priors) for _ in range(M)]
     vba=statistics.mean(conditional_policy_value(ag,th,ba) for th in ths)
     vpi=statistics.mean(known_theta_optimal_value(ag,th) for th in ths)
     vb1=statistics.mean(conditional_policy_value(ag,th,my) for th in ths)
     cp['mc_reps'][key]={'V_BA':vba,'V_PI':vpi,'V_B1':vb1,'EVPI':vpi-vba,'R_comp':vba-vb1,'R_total':vpi-vb1}
     save(cp)
    reps.append(cp['mc_reps'][key])
   metrics={}
   refs={'V_BA':truth['V_BA'],'V_PI':truth['V_PI'],'V_B1':truth['V_B1'],'EVPI':truth['EVPI'],'R_comp':truth['R_comp_B1'],'R_total':truth['R_total_B1']}
   for nm in refs:
    errs=[r[nm]-refs[nm] for r in reps]
    metrics[nm]={'bias':statistics.mean(errs),'rmse':math.sqrt(statistics.mean(e*e for e in errs)),
                 'mae':statistics.mean(abs(e) for e in errs)}
   closures=[r['R_total']-(r['EVPI']+r['R_comp']) for r in reps]
   metrics['closure']={'max_abs':max(abs(x) for x in closures),'mean_abs':statistics.mean(abs(x) for x in closures)}
   rows.append({'M':M,'metrics':metrics})
  agents_out.append({'agent':ag.agent_id,'horizon':ag.horizon,'priors':ag.priors,
   'quadrature':{'order16':quad[(ag.agent_id,16)],'order32':quad[(ag.agent_id,32)],'order64':quad[(ag.agent_id,64)],
    'VBA_dp_vs_quad64_abs':abs(quad[(ag.agent_id,64)]['V_BA']-dp.value(remaining=ag.horizon)),
    'max_abs_order32_vs64':max(abs(quad[(ag.agent_id,32)][k]-quad[(ag.agent_id,64)][k]) for k in ('V_BA','V_PI','V_B1','EVPI','R_comp_B1','R_total_B1'))},
   'mc_calibration':rows})
 out={'classification':'development_only_G2_calibration','method':'Gauss-Jacobi tensor quadrature orders 16/32/64; independent prior Monte Carlo replications M={16,32,64,128,256}; exact conditional policy evaluation.',
  'replications_per_M':REPS,'agents':agents_out,
  'limitations':['Development-only; not the frozen G2 gate.','Quadrature order 64 is a numerical reference, not a formal analytic certificate.','This calibrates Bayes-adaptive, perfect-information, and B1-relative values; it does not yet calibrate posterior-sampled planner estimates at every compute budget.'],
  'wall_time_seconds':time.time()-t0,'checkpoint_node_count':len(cp['quadrature_nodes']),'checkpoint_mc_rep_count':len(cp['mc_reps'])}
 OUT.write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
