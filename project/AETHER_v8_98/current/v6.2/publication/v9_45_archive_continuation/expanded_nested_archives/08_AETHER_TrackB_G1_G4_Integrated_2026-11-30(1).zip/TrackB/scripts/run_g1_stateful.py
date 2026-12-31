from __future__ import annotations
import json, random, statistics, sys, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from triage_b.arena_deep_stateful import StatefulSpec, StatefulArena, ExactStatefulDP, b1_action, depth_d_expectimax_action, derive_agent_seed
from triage_b.posterior_sampling_stateful import posterior_sampled_action
ROOT=Path(__file__).resolve().parents[1]
roots=[x['seed'] for x in json.loads((ROOT/'configs/trackB/development_seed_roots.json').read_text())['roots']]
def agent_seed(root,aid): return derive_agent_seed(root,aid)
agents=[
 StatefulSpec('stateful-low',4,((1.,1.),(1.,1.)),.75,.02,.10,.20,1.00),
 StatefulSpec('stateful-mid',6,((.7,.9),(1.2,.8)),1.00,.025,.12,.20,1.10),
 StatefulSpec('stateful-high',8,((1.5,1.0),(.8,1.4)),1.30,.03,.14,.18,1.15),
]
def evaluate(spec,seed,method,depth=1,M=16):
 env=StatefulArena(spec,seed); ps=seed^0xD1B54A32D192ED03
 while env.t<spec.horizon:
  rem=spec.horizon-env.t
  if method=='B1': a=b1_action(spec,env.counts,env.invested,rem)
  elif method=='expectimax': a=depth_d_expectimax_action(spec,env.counts,env.invested,rem,depth)
  elif method=='posterior_sampled': a=posterior_sampled_action(spec,env.counts,env.invested,rem,trajectories_per_action=M,seed=ps+env.t*1000003)
  else: raise ValueError(method)
  env.step(a)
 return env.total_reward

def ci95(x,reps=10000,seed=77):
 r=random.Random(seed); n=len(x); m=[]
 for _ in range(reps): m.append(sum(x[r.randrange(n)] for _ in range(n))/n)
 m.sort(); return [m[int(.025*reps)],m[int(.975*reps)]]
# Same 32/32 development split; two configurations per competitor.
tune,held=roots[:32],roots[32:]
configs={'expectimax_depths':[1,2],'posterior_trajectories_per_action':[16,32], 'tune_roots':32,'heldout_roots':32}
tune_scores={}
for d in configs['expectimax_depths']:
 v=[evaluate(a,agent_seed(sd,a.agent_id),'expectimax',depth=d) for a in agents for sd in tune]
 tune_scores[f'expectimax_d{d}']=statistics.mean(v)
for m in configs['posterior_trajectories_per_action']:
 v=[evaluate(a,agent_seed(sd,a.agent_id),'posterior_sampled',M=m) for a in agents for sd in tune]
 tune_scores[f'posterior_M{m}']=statistics.mean(v)
dsel=max(configs['expectimax_depths'],key=lambda d:tune_scores[f'expectimax_d{d}'])
msel=max(configs['posterior_trajectories_per_action'],key=lambda m:tune_scores[f'posterior_M{m}'])
records=[]
for ai,a in enumerate(agents):
 oracle=ExactStatefulDP(a).value(remaining=a.horizon)
 payoff_range=(a.invested_success_reward - min(-a.invest_cost,-a.probe_cost,0))*a.stake
 for ri,sd in enumerate(held):
  s=agent_seed(sd,a.agent_id)
  rw={'B1':evaluate(a,s,'B1'),'expectimax':evaluate(a,s,'expectimax',depth=dsel),
      'posterior_sampled':evaluate(a,s,'posterior_sampled',M=msel)}
  reg={k:(oracle-v)/(payoff_range*a.horizon) for k,v in rw.items()}
  records.append({'agent':a.agent_id,'root_index':ri,'root_seed':sd,'agent_seed':s,'oracle':oracle,'rewards':rw,'normalized_regret':reg})
summary={}
for comp in ('B1','expectimax'):
 dif=[]
 for ri in range(len(held)):
  rr=[x for x in records if x['root_index']==ri]
  dif.append(statistics.mean([x['normalized_regret'][comp]-x['normalized_regret']['posterior_sampled'] for x in rr]))
 summary[comp]={'mean_improvement':statistics.mean(dif),'ci95_paired_cluster':ci95(dif,seed=20261130+(0 if comp=='B1' else 1)),
                'positive_clusters':sum(x>0 for x in dif),'n_clusters':len(dif)}
passed=all(x['mean_improvement']>=.02 and x['ci95_paired_cluster'][0]>0 for x in summary.values())
out={
 'classification':'development_only_G1_stateful_design_v2',
 'testbed_semantics':'Beta-Bernoulli contexts; explicit probe action (cost + observation), invest action (cost + persistent state), and harvest action (state-dependent delayed reward + observation).',
 'agents':[{'agent_id':a.agent_id,'horizon':a.horizon,'priors':a.priors,'stake':a.stake,'probe_cost':a.probe_cost,'invest_cost':a.invest_cost,'uninvested_success_reward':a.uninvested_success_reward,'invested_success_reward':a.invested_success_reward} for a in agents],
 'seed_partition':{'tuning_roots':tune,'heldout_development_roots':held},'tuning_configs':configs,'tuning_scores_mean_reward':tune_scores,
 'selected_expectimax_depth':dsel,'selected_posterior_trajectories_per_action':msel,
 'gate_margin_delta_nec':.02,'gate_summaries':summary,'G1_pass':passed,
 'records':records,
 'notes':['Agent RNG streams are stable SHA-256-derived from each root and agent ID; methods are paired within agent/root.',
          'True theta is only stored in StatefulArena; all planner functions accept posterior counts and public state only.',
          'Posterior-sampled planner uses posterior root-world sampling, forced-root full trajectories, fresh posterior draws at every simulated replan, and exact known-theta finite-horizon continuation optimization for each private draw.',
          'Expectimax terminal evaluator is B1 replanning; depth tuned over {1,2}.']}
path=ROOT/'results/trackB/dev/g1_stateful_design_v2.json'; path.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='records'},indent=2))
