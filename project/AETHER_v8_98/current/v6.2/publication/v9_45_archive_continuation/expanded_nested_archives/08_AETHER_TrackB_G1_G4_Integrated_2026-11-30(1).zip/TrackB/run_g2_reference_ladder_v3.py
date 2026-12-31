from __future__ import annotations
import json,sys,time
from pathlib import Path
from scipy.special import roots_jacobi
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'src'))
from triage_b.arena_deep_stateful import StatefulSpec,ExactStatefulDP,b1_action,depth_d_expectimax_action
from triage_b.stateful_exact_calibration import conditional_policy_value,known_theta_optimal_value
AGENTS=[StatefulSpec('g2-low',4,((1.,1.),(1.,1.)),.75,.02,.10,.20,1.,1.),StatefulSpec('g2-mid',6,((.7,.9),(1.2,.8)),1.,.025,.12,.20,1.1,1.)]
ORDER=32
OUT=ROOT/'results/trackB/dev/g2_reference_ladder_v3.json'
def quadrature(spec, policy, order=ORDER):
 nodes=[];weights=[]
 for a,b in spec.priors:
  x,w=roots_jacobi(order,b-1.,a-1.); nodes.append([(float(z)+1)/2 for z in x]); sw=sum(map(float,w));weights.append([float(q)/sw for q in w])
 total=0.
 for i,x in enumerate(nodes[0]):
  for j,y in enumerate(nodes[1]): total+=weights[0][i]*weights[1][j]*conditional_policy_value(spec,(x,y),policy)
 return total
def main():
 t0=time.time();out={'classification':'development_only_G2_reference_planner_ladder_v3','quadrature_order':ORDER,'agents':[]}
 for spec in AGENTS:
  dp=ExactStatefulDP(spec); ba=lambda c,m,r:dp.best_action(c,m,r)
  vba=dp.value(remaining=spec.horizon)
  vpi=0.
  # Integrate exact per-theta perfect-information values.
  nodes=[];weights=[]
  for a,b in spec.priors:
   x,w=roots_jacobi(ORDER,b-1.,a-1.);nodes.append([(float(z)+1)/2 for z in x]);sw=sum(map(float,w));weights.append([float(q)/sw for q in w])
  for i,x in enumerate(nodes[0]):
   for j,y in enumerate(nodes[1]):vpi+=weights[0][i]*weights[1][j]*known_theta_optimal_value(spec,(x,y))
  rows=[]
  for depth in range(1,spec.horizon+1):
   pol=lambda c,m,r,d=depth:depth_d_expectimax_action(spec,c,m,r,d)
   vref=quadrature(spec,pol)
   rows.append({'depth':depth,'V_BA_reference_policy':vref,'reference_gap_to_exact_BA':vba-vref,
    'EVPI_reference':vpi-vref,'R_comp_reference_vs_depth_policy':vref-vref,
    'R_total_reference':vpi-vref,'split_closure':(vpi-vref)-((vpi-vref)+(vref-vref))})
  # Also calculate planner-vs-reference computational gap using B1 as fixed approximate policy.
  b1=lambda c,m,r:b1_action(spec,c,m,r); vb1=quadrature(spec,b1)
  for row in rows:
   row['R_comp_reference_vs_B1']=row['V_BA_reference_policy']-vb1
   row['EVPI_reference_plus_Rcomp_reference']=row['EVPI_reference']+row['R_comp_reference_vs_B1']
   row['exact_total_regret_B1']=vpi-vb1
   row['split_sum_error']=row['EVPI_reference_plus_Rcomp_reference']-row['exact_total_regret_B1']
  out['agents'].append({'agent':spec.agent_id,'horizon':spec.horizon,'V_BA_exact_DP':vba,'V_PI_quadrature':vpi,'V_B1':vb1,'exact_EVPI':vpi-vba,'exact_Rcomp_B1':vba-vb1,'ladder':rows})
 out['wall_time_seconds']=time.time()-t0;out['limitations']=['Development-only.','Quadrature order 32 is numerically converged against order 64 to the previously recorded 1e-4 scale, not an analytic certificate.','Depth-d expectimax references are policy baselines, not independently tuned large-instance reference planners. This ladder isolates how an undershooting feasible policy shifts EVPI/R_comp split.']
 OUT.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
