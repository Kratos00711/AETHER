"""Development-only G1 candidate evaluation for root-sampled posterior MCTS."""
from __future__ import annotations
import hashlib,json,random,statistics,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent; sys.path.insert(0,str(ROOT/'src'))
from triage_b.arena_deep_stateful import StatefulSpec,StatefulArena,ExactStatefulDP,b1_action,depth_d_expectimax_action,derive_agent_seed
from triage_b.posterior_sampling_stateful import root_sampled_mcts_action
SEEDS=ROOT/'configs/trackB/development_seed_roots.json'; OUT=ROOT/'results/trackB/dev/g1_root_sampled_mcts_v1.json'
AGENTS=[
 StatefulSpec('stateful-low-v4',4,((1.,1.),(1.,1.)),.75,.02,.10,.20,1.,1.),
 StatefulSpec('stateful-mid-v4',6,((.7,.9),(1.2,.8)),1.,.025,.12,.20,1.10,1.),
 StatefulSpec('stateful-high-v4',8,((1.5,1.),(.8,1.4)),1.3,.03,.14,.18,1.15,1.)]
MS=[64,128,256]; CS=[1.4]; TUNE_REPS=2; EVAL_REPS=8
CP=ROOT/'results/trackB/dev/g1_root_sampled_mcts_v1_checkpoint.json'

def sd(*x):return int.from_bytes(hashlib.sha256('|'.join(map(str,x)).encode()).digest()[:8],'big')
def norm(s):return ((max(s.uninvested_success_reward,s.invested_success_reward)*s.stake)-(-max(s.probe_cost,s.invest_cost)*s.stake))*s.horizon
def run_episode(s,theta,root,rep,method,depth=1,M=256,c=1.4):
 rs=derive_agent_seed(root,s.agent_id); env=StatefulArena(s,sd(rs,rep,'env'),theta=theta); pseed=sd(rs,rep,method,depth,M,c)
 while env.t<s.horizon:
  rem=s.horizon-env.t
  if method=='B1':a=b1_action(s,env.counts,env.invested,rem)
  elif method=='expectimax':a=depth_d_expectimax_action(s,env.counts,env.invested,rem,depth)
  elif method=='mcts':a=root_sampled_mcts_action(s,env.counts,env.invested,rem,simulations=M,seed=pseed+env.t*1000003,exploration=c)
  env.step(a)
 return env.total_reward

def main():
 roots=[r['seed'] for r in json.loads(SEEDS.read_text())['roots']]; tune=roots[:32]; held=roots[32:64]
 cp=json.loads(CP.read_text()) if CP.exists() else {'scores':{}}
 scores={(int(k.split('|')[0]),float(k.split('|')[1])):v for k,v in cp['scores'].items()}
 for M in MS:
  for c in CS:
   if (M,c) in scores: continue
   vals=[]
   for ag in AGENTS:
    for root in tune:
     rr=random.Random(sd(root,ag.agent_id,'theta')); th=tuple(rr.betavariate(a,b) for a,b in ag.priors)
     for rep in range(TUNE_REPS): vals.append(run_episode(ag,th,root,rep,'mcts',M=M,c=c)/norm(ag))
   scores[(M,c)]=statistics.mean(vals); cp['scores'][f'{M}|{c}']=scores[(M,c)]; CP.write_text(json.dumps(cp,indent=2)); print('TUNED',M,c,scores[(M,c)],flush=True)
 Msel,csel=max(scores,key=scores.get)
 records=[]
 for ai,ag in enumerate(AGENTS):
  oracle=ExactStatefulDP(ag).value(remaining=ag.horizon)
  for ri,root in enumerate(held):
   rr=random.Random(sd(root,ag.agent_id,'theta')); th=tuple(rr.betavariate(a,b) for a,b in ag.priors); vals={}
   for method in ('B1','expectimax','mcts'):
    for rep in range(EVAL_REPS):
     if method=='B1':v=run_episode(ag,th,root,rep,method)
     elif method=='expectimax':v=run_episode(ag,th,root,rep,method,depth=1)
     else:v=run_episode(ag,th,root,rep,method,M=Msel,c=csel)
     vals.setdefault(method,[]).append(v)
   means={k:statistics.mean(v) for k,v in vals.items()}; scale=norm(ag)
   regs={k:(oracle-v)/scale for k,v in means.items()}
   records.append({'agent':ag.agent_id,'root_index':ri,'root_seed':root,'theta':th,'exact_bayes_adaptive_value':oracle,'policy_expected_reward_mc':means,'normalized_regret_mc':regs})
 diffs={}
 for comp in ('B1','expectimax'):
  clusters=[]
  for ri in range(len(held)):
   rr=[r for r in records if r['root_index']==ri]
   clusters.append(statistics.mean([r['normalized_regret_mc'][comp]-r['normalized_regret_mc']['mcts'] for r in rr]))
  rng=random.Random(sd('mcts-ci',comp)); boots=[]
  for _ in range(10000):boots.append(statistics.mean(clusters[rng.randrange(len(clusters))] for _ in clusters))
  boots.sort(); obs=statistics.mean(clusters); rr=random.Random(sd('mcts-p',comp)); ge=sum(statistics.mean(x*(1 if rr.getrandbits(1) else -1) for x in clusters)>=obs for _ in range(10000))
  diffs[comp]={'mean_improvement':obs,'ci95':[boots[250],boots[9749]],'signflip_p':(ge+1)/10001,'positive_clusters':sum(x>0 for x in clusters),'clusters':clusters}
 out={'classification':'development_only_G1_root_sampled_posterior_MCTS_v1','algorithm':'Root-sampled posterior MCTS; UCB tree policy; posterior-mean B1 rollout; tree nodes are observable belief states; one posterior latent model per simulation.','tuning_roots':tune,'heldout_development_roots':held,'candidate_scores_normalized_return':{f'M{m}_c{c}':v for (m,c),v in scores.items()},'selected':{'simulations':Msel,'exploration':csel},'replications':{'tuning':TUNE_REPS,'heldout':EVAL_REPS},'gate_margin':.02,'comparisons':diffs,'records':records,'G1_pass':all(x['mean_improvement']>=.02 and x['ci95'][0]>0 and x['signflip_p']<.05 for x in diffs.values()),'limitations':['Development only; existing seed family is already development-exposed.','One root theta draw per root-agent; inner policy replications estimate conditional expectation.','MCTS candidate family limited to the declared M and exploration grid.','No confirmatory evidence.']}
 OUT.write_text(json.dumps(out,indent=2)+'\n');print('FINAL',json.dumps({k:v for k,v in out.items() if k!='records'},indent=2))
if __name__=='__main__':main()
