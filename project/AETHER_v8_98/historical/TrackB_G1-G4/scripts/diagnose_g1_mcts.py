import json, random, hashlib, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from triage_b.arena_deep_stateful import StatefulSpec, ExactStatefulDP, derive_agent_seed
from triage_b.posterior_sampling_stateful import root_sampled_mcts_action
SEED_FILE=ROOT/'configs/trackB/development_seed_roots.json'
AGENTS=[
 StatefulSpec('stateful-low-v4',4,((1.,1.),(1.,1.)),.75,.02,.10,.20,1.,1.),
 StatefulSpec('stateful-mid-v4',6,((.7,.9),(1.2,.8)),1.,.025,.12,.20,1.10,1.),
 StatefulSpec('stateful-high-v4',8,((1.5,1.),(.8,1.4)),1.3,.03,.14,.18,1.15,1.)]
def seed64(*p): return int.from_bytes(hashlib.sha256('|'.join(map(str,p)).encode()).digest()[:8],'big')
roots=[x['seed'] for x in json.loads(SEED_FILE.read_text())['roots']][32:64]
configs=[(m,c) for m in (64,128,256,512) for c in (.35,.7,1.0,1.4)]
out={'classification':'development_only_G1_MCTS_root_action_diagnostic','configs':{},'agents':{},'note':'Root-state action regret diagnostic only; not episode-level G1 gate.'}
for ag in AGENTS:
 dp=ExactStatefulDP(ag); rows=[]
 for ri,root in enumerate(roots):
  theta_seed=seed64(root,ag.agent_id,'theta'); rr=random.Random(theta_seed)
  theta=tuple(rr.betavariate(a,b) for a,b in ag.priors)
  # root prior state is identical across roots; theta is used only for pairing the diagnostic seed, not planner input.
  vals=dp.action_values((0,)*(2*len(ag.priors)),0,ag.horizon); best=max(vals.values())
  for m,c in configs:
   a=root_sampled_mcts_action(ag,(0,)*(2*len(ag.priors)),0,ag.horizon,simulations=m,seed=seed64(root,ag.agent_id,m,c),exploration=c)
   rows.append({'root':ri,'M':m,'c':c,'regret':best-vals[a],'action':[a.kind,a.context]})
 out['agents'][ag.agent_id]=rows
for m,c in configs:
 vals=[r['regret'] for ag in out['agents'].values() for r in ag if r['M']==m and r['c']==c]
 out['configs'][f'M{m}_c{c}']={'mean_root_action_regret':sum(vals)/len(vals),'max_root_action_regret':max(vals),'n':len(vals)}
p=ROOT/'results/trackB/dev/g1_mcts_root_diagnostic.json'; p.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out['configs'],indent=2)); print('saved',p)
