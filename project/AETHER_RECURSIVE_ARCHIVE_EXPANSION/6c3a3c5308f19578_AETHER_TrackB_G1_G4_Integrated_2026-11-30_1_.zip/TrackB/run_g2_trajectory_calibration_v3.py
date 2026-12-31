from __future__ import annotations
import json, math, random, statistics, time, sys
from functools import lru_cache
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from triage_b.arena_deep_stateful import StatefulSpec, StatefulArena, ExactStatefulDP, b1_action, legal_actions, transition
from triage_b.stateful_exact_calibration import quadrature_policy_values

AGENTS=[
 StatefulSpec('g2-low',4,((1.,1.),(1.,1.)),.75,.02,.10,.20,1.00,1.0),
 StatefulSpec('g2-mid',6,((.7,.9),(1.2,.8)),1.0,.025,.12,.20,1.10,1.0),
]
MS=[32,64,128,256,512,1024,2048]
REPS=80
EPISODES_PER_THETA=2
OUT=ROOT/'results/trackB/dev/g2_trajectory_calibration_v3.json'
CP=ROOT/'results/trackB/dev/g2_trajectory_calibration_v3_checkpoint.json'

def known_theta_policy(spec, theta):
    k=len(spec.priors)
    @lru_cache(None)
    def val(counts,mask,rem):
        if rem<=0:return 0.0
        best=-float('inf')
        for a in legal_actions(spec,mask):
            if a.kind=='invest':
                ns,r=transition(spec,(counts,mask),a,0); q=r+val(ns[0],ns[1],rem-1)
            else:
                p=theta[a.context]; q=0.0
                for y,py in ((1,p),(0,1-p)):
                    ns,r=transition(spec,(counts,mask),a,y); q+=py*(r+val(ns[0],ns[1],rem-1))
            if q>best:best=q
        return best
    @lru_cache(None)
    def act(counts,mask,rem):
        if rem<=0:return None
        best=-float('inf'); ba=None
        for a in legal_actions(spec,mask):
            if a.kind=='invest':
                ns,r=transition(spec,(counts,mask),a,0); q=r+val(ns[0],ns[1],rem-1)
            else:
                p=theta[a.context]; q=0.0
                for y,py in ((1,p),(0,1-p)):
                    ns,r=transition(spec,(counts,mask),a,y); q+=py*(r+val(ns[0],ns[1],rem-1))
            if q>best+1e-12:best=q;ba=a
        return ba
    return lambda counts,mask,rem: act(counts,mask,rem)

def run_episode(spec,theta,policy,seed):
    env=StatefulArena(spec,seed,theta=theta)
    for _ in range(spec.horizon):
        a=policy(env.counts,env.invested,spec.horizon-env.t)
        if a is None:break
        env.step(a)
    return env.total_reward

def one_rep(spec, M, rep_seed):
    rng=random.Random(rep_seed)
    dp=ExactStatefulDP(spec)
    sums={'V_BA':0.0,'V_PI':0.0,'V_B1':0.0}
    for m in range(M):
        theta=tuple(rng.betavariate(a,b) for a,b in spec.priors)
        pi=known_theta_policy(spec,theta)
        # Shared per-trajectory seeds are common random numbers; each method retains its marginal law.
        for ep in range(EPISODES_PER_THETA):
            es=rng.getrandbits(64)
            ba=lambda c,mask,rem,dp=dp: dp.best_action(c,mask,rem)
            b1=lambda c,mask,rem,spec=spec: b1_action(spec,c,mask,rem)
            sums['V_BA']+=run_episode(spec,theta,ba,es)
            sums['V_PI']+=run_episode(spec,theta,pi,es)
            sums['V_B1']+=run_episode(spec,theta,b1,es)
    den=M*EPISODES_PER_THETA
    v={k:x/den for k,x in sums.items()}
    v['EVPI']=v['V_PI']-v['V_BA']
    v['R_comp']=v['V_BA']-v['V_B1']
    v['R_total']=v['V_PI']-v['V_B1']
    v['closure']=v['R_total']-(v['EVPI']+v['R_comp'])
    return v

def main():
 t0=time.time(); cp=json.loads(CP.read_text()) if CP.exists() else {'reps':{}}
 out={'classification':'development_only_G2_full_trajectory_calibration_v3','estimator':'Nested posterior Monte Carlo; draw theta from prior, execute complete trajectories under exact Bayes-adaptive, known-theta optimal, and B1 policies; independent real-environment trajectory randomness; common random numbers paired across policies.','M_grid':MS,'replications_per_M':REPS,'episodes_per_theta':EPISODES_PER_THETA,'agents':[]}
 for ai,spec in enumerate(AGENTS):
  truth=quadrature_policy_values(spec,64)
  rows=[]
  for M in MS:
   reps=[]
   for rep in range(REPS):
    key=f'{spec.agent_id}|M{M}|rep{rep}'
    if key not in cp['reps']:
     cp['reps'][key]=one_rep(spec,M,20261130+ai*100000000+M*10000+rep)
     tmp=CP.with_suffix('.tmp');tmp.write_text(json.dumps(cp));tmp.replace(CP)
    reps.append(cp['reps'][key])
   refs={'V_BA':truth['V_BA'],'V_PI':truth['V_PI'],'EVPI':truth['EVPI'],'R_comp':truth['R_comp_B1'],'R_total':truth['R_total_B1']}
   metrics={}
   for nm,target in refs.items():
    err=[x[nm]-target for x in reps]
    metrics[nm]={'bias':statistics.mean(err),'rmse':math.sqrt(statistics.mean(e*e for e in err)),'mae':statistics.mean(abs(e) for e in err),'empirical_sd':statistics.stdev([x[nm] for x in reps])}
   cl=[x['closure'] for x in reps]
   metrics['closure']={'mean':statistics.mean(cl),'max_abs':max(abs(x) for x in cl),'rmse':math.sqrt(statistics.mean(x*x for x in cl))}
   rows.append({'M':M,'metrics':metrics})
  out['agents'].append({'agent':spec.agent_id,'horizon':spec.horizon,'exact_quadrature64_reference':truth,'trajectory_mc':rows})
 out['wall_time_seconds']=time.time()-t0
 out['limitations']=['Development-only; no confirmatory seeds.','Quadrature order 64 is a high-accuracy numerical reference, not a formal certificate.','Monte Carlo trajectory estimator evaluates Bayes-adaptive and known-theta optimal policies exactly in decision logic but estimates their expected returns from finite real trajectories.','R_comp is calibrated for the B1 policy here; planner-specific R_comp needs the same protocol with the exact planner policy class.']
 OUT.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
