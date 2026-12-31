"""G1 development redesign v4: coherent Beta-Bernoulli posterior and tuning parity.

Development roots only. Resumable, checkpointed by agent/root/method task.
"""
from __future__ import annotations
import hashlib, json, random, statistics, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from triage_b.arena_deep_stateful import StatefulSpec, StatefulArena, ExactStatefulDP, b1_action, depth_d_expectimax_action, derive_agent_seed
from triage_b.posterior_sampling_stateful import posterior_sampled_action
SEED_FILE=ROOT/'configs/trackB/development_seed_roots.json'
OUT=ROOT/'results/trackB/dev/g1_stateful_v5.json'
CP=ROOT/'results/trackB/dev/g1_stateful_v5_checkpoint.json'
N_TUNE=4
N_EVAL=8
BOOT=10000
AGENTS=[
 StatefulSpec('stateful-low-v4',4,((1.,1.),(1.,1.)),.75,.02,.10,.20,1.00,1.0),
 StatefulSpec('stateful-mid-v4',6,((.7,.9),(1.2,.8)),1.00,.025,.12,.20,1.10,1.0),
 StatefulSpec('stateful-high-v4',8,((1.5,1.0),(.8,1.4)),1.30,.03,.14,.18,1.15,1.0),
]
DEPTHS=[1,2]
MS=[16,32]

def seed64(*parts):
 b='|'.join(map(str,parts)).encode(); return int.from_bytes(hashlib.sha256(b).digest()[:8],'big')
def theta_for(spec,root):
 r=random.Random(seed64(root,spec.agent_id,'theta')); return tuple(r.betavariate(a,b) for a,b in spec.priors)
def scale_for(s):
 hi=max(0.,s.uninvested_success_reward,s.invested_success_reward)*s.stake
 lo=-max(s.probe_cost,s.invest_cost)*s.stake
 return (hi-lo)*s.horizon
def episode(s,theta,root,rep,method,depth=1,M=32):
 rs=derive_agent_seed(root,s.agent_id)
 env=StatefulArena(s,seed64(rs,rep,'env'),theta=theta)
 pseed=seed64(rs,rep,method,'policy')
 while env.t<s.horizon:
  rem=s.horizon-env.t
  if method=='B1': a=b1_action(s,env.counts,env.invested,rem)
  elif method=='expectimax': a=depth_d_expectimax_action(s,env.counts,env.invested,rem,depth)
  elif method=='posterior_sampled': a=posterior_sampled_action(s,env.counts,env.invested,rem,trajectories_per_action=M,seed=pseed+env.t*1000003)
  else: raise ValueError(method)
  env.step(a)
 return env.total_reward

def boot_ci(x,seed):
 r=random.Random(seed); n=len(x); z=[]
 for _ in range(BOOT): z.append(statistics.mean(x[r.randrange(n)] for _ in range(n)))
 z.sort(); return [z[int(.025*BOOT)],z[min(BOOT-1,int(.975*BOOT))]]
def signflip(x,seed):
 r=random.Random(seed); obs=statistics.mean(x); ge=0
 for _ in range(BOOT):
  v=statistics.mean(a*(1 if r.getrandbits(1) else -1) for a in x)
  ge += v>=obs
 return (ge+1)/(BOOT+1)
def loadcp():
 if CP.exists(): return json.loads(CP.read_text())
 z={'classification':'development_only_G1_v5_checkpoint','tasks':{},'created':time.time()}
 savecp(z); return z
def savecp(z):
 tmp=CP.with_suffix('.tmp'); tmp.write_text(json.dumps(z)); tmp.replace(CP)
def main():
 roots=[x['seed'] for x in json.loads(SEED_FILE.read_text())['roots']]
 if len(roots)<64: raise RuntimeError('64 development roots required')
 tune,held=roots[:32],roots[32:64]
 cp=loadcp()
 # Tune every candidate on same roots, agents, replications and normalized metric.
 tune_summary={}
 for method,configs in [('expectimax',DEPTHS),('posterior_sampled',MS)]:
  for cfg in configs:
   vals=[]
   for ag in AGENTS:
    for root in tune:
     th=theta_for(ag,derive_agent_seed(root,ag.agent_id))
     for rep in range(N_TUNE):
      key=f'tune|{method}|{cfg}|{ag.agent_id}|{root}|{rep}'
      if key not in cp['tasks']:
       kw={'depth':cfg} if method=='expectimax' else {'M':cfg}
       cp['tasks'][key]=episode(ag,th,root,rep,method,**kw)/scale_for(ag); savecp(cp)
      vals.append(cp['tasks'][key])
   tune_summary[f'{method}_{cfg}']=statistics.mean(vals)
 dsel=max(DEPTHS,key=lambda x:tune_summary[f'expectimax_{x}'])
 msel=max(MS,key=lambda x:tune_summary[f'posterior_sampled_{x}'])
 records=[]
 for ai,ag in enumerate(AGENTS):
  oracle=ExactStatefulDP(ag).value(remaining=ag.horizon)
  for ri,root in enumerate(held):
   th=theta_for(ag,derive_agent_seed(root,ag.agent_id)); means={}
   for method in ('B1','expectimax','posterior_sampled'):
    vals=[]
    for rep in range(N_EVAL):
     key=f'eval|{method}|{ag.agent_id}|{root}|{rep}'
     if key not in cp['tasks']:
      kw={'depth':dsel} if method=='expectimax' else ({'M':msel} if method=='posterior_sampled' else {})
      cp['tasks'][key]=episode(ag,th,root,rep,method,**kw); savecp(cp)
     vals.append(cp['tasks'][key])
    means[method]=statistics.mean(vals)
   scale=scale_for(ag)
   regs={k:(oracle-v)/scale for k,v in means.items()}
   records.append({'agent':ag.agent_id,'root_index':ri,'root_seed':root,'theta':list(th),
    'exact_bayes_adaptive_value':oracle,'policy_expected_reward_mc':means,'normalized_regret_mc':regs})
 summaries={}
 for comp in ('B1','expectimax'):
  dif=[]
  for ri in range(len(held)):
   rr=[x for x in records if x['root_index']==ri]
   dif.append(statistics.mean([x['normalized_regret_mc'][comp]-x['normalized_regret_mc']['posterior_sampled'] for x in rr]))
  summaries[comp]={'mean_improvement':statistics.mean(dif),'ci95_paired_root_cluster':boot_ci(dif,seed64('ci',comp)),
   'one_sided_signflip_p':signflip(dif,seed64('p',comp)),'positive_clusters':sum(x>0 for x in dif),'n_clusters':len(dif),'cluster_values':dif}
 passed=all(x['mean_improvement']>=.02 and x['ci95_paired_root_cluster'][0]>0 and x['one_sided_signflip_p']<.05 for x in summaries.values())
 out={'classification':'development_only_G1_stateful_v5','testbed':'Beta-Bernoulli two-context; probe cost+observation; invest cost+persistent investment state; harvest state-dependent reward+observation.',
  'redesign':'v5: corrected Beta-Bernoulli observation indexing (success increments alpha/success count; failure increments beta/failure count); all learning_rate=1.0; same normalized-return tuning metric; all learning_rate=1.0 for coherent Beta-Bernoulli posterior; all tuning methods use the same normalized-return metric; tuning configs M={16,32}, expectimax depth={1,2}; 8 independent outcome replications per held-out root-agent-method.',
  'agents':[{'agent_id':a.agent_id,'horizon':a.horizon,'priors':a.priors,'stake':a.stake,'probe_cost':a.probe_cost,'invest_cost':a.invest_cost,'uninvested_success_reward':a.uninvested_success_reward,'invested_success_reward':a.invested_success_reward,'learning_rate':a.learning_rate} for a in AGENTS],
  'seed_partition':{'tuning_roots':tune,'heldout_development_roots':held},'tuning':{'candidate_scores_mean_normalized_return':tune_summary,'selected_expectimax_depth':dsel,'selected_posterior_trajectories_per_action':msel,'replications_per_root_agent_config':N_TUNE},
  'evaluation':{'replications_per_root_agent_method':N_EVAL,'bootstrap_replicates':BOOT,'ci':'two-sided percentile 95%','randomization':'one-sided paired root-cluster sign-flip, alpha=.05'},
  'gate_margin_delta_nec':.02,'gate_summaries':summaries,'G1_pass':passed,'task_count':len(cp['tasks']),'records':records,
  'provenance_note':'The transition implementation is unchanged from v4. v5 changes the posterior-sampling tuning candidate set to M={16,32}; v4 results are not invalidated by an observation-indexing bug.',
  'limitations':['Development-only; all roots have already been used for Track B development.','Inner policy-value Monte Carlo uncertainty remains nested within root clusters; 8 replications are used in the feasibility-amended v5 runner.','Synthetic two-context testbed only; no asynchronous multi-agent shared allocator.','Posterior-sampled planner is not canonical BAMCP.']}
 OUT.write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps({k:v for k,v in out.items() if k!='records'},indent=2))
 print('OUTPUT='+str(OUT))
if __name__=='__main__': main()
