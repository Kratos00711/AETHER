"""Corrected Stage-1 G1 evaluation: expected policy values, not single realized returns.
Development roots only. Each root defines one latent world; repeated independent
outcome replications estimate each policy's conditional expected return.
"""
from __future__ import annotations
import hashlib, json, math, random, statistics, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from triage_b.arena_deep_stateful import (StatefulSpec, StatefulArena, ExactStatefulDP,
    b1_action, depth_d_expectimax_action, derive_agent_seed)
from triage_b.posterior_sampling_stateful import posterior_sampled_action
SEED_FILE=ROOT/'configs/trackB/development_seed_roots.json'
OUT=ROOT/'results/trackB/dev/g1_stateful_corrected.json'
LOG=ROOT/'results/trackB/dev/g1_stateful_corrected.log'
N_REPS_TUNE=4
N_REPS_GATE=8
BOOT=10000
AGENTS=[
 StatefulSpec('stateful-low',4,((1.,1.),(1.,1.)),.75,.02,.10,.20,1.00,1.0),
 StatefulSpec('stateful-mid',6,((.7,.9),(1.2,.8)),1.00,.025,.12,.20,1.10,0.8),
 StatefulSpec('stateful-high',8,((1.5,1.0),(.8,1.4)),1.30,.03,.14,.18,1.15,0.6),
]
CONFIGS={'expectimax_depths':[1,2], 'posterior_trajectories_per_action':[16,32],
         'tuning_roots':32,'heldout_roots':32,
         'replications_per_root_agent_method_config':N_REPS_TUNE}

def seed64(*parts):
    b='|'.join(map(str,parts)).encode()
    return int.from_bytes(hashlib.sha256(b).digest()[:8],'big')

def theta_for(spec,root_seed):
    rng=random.Random(seed64(root_seed,spec.agent_id,'latent-world'))
    return tuple(rng.betavariate(a,b) for a,b in spec.priors)

def reward_range(spec):
    hi=max(0.0,spec.uninvested_success_reward,spec.invested_success_reward)*spec.stake
    lo=-max(spec.probe_cost,spec.invest_cost)*spec.stake
    return hi-lo

def episode(spec,theta,root_seed,rep,method,depth=1,M=16):
    env_seed=seed64(root_seed,spec.agent_id,rep,'environment')
    policy_seed=seed64(root_seed,spec.agent_id,rep,method,'policy')
    env=StatefulArena(spec,env_seed,theta=theta)
    while env.t<spec.horizon:
        rem=spec.horizon-env.t
        if method=='B1':
            action=b1_action(spec,env.counts,env.invested,rem)
        elif method=='expectimax':
            action=depth_d_expectimax_action(spec,env.counts,env.invested,rem,depth)
        elif method=='posterior_sampled':
            action=posterior_sampled_action(spec,env.counts,env.invested,rem,
                trajectories_per_action=M,seed=policy_seed+env.t*1000003)
        else: raise ValueError(method)
        env.step(action)
    return env.total_reward

def conditional_mean(spec,theta,root_seed,method,depth=1,M=16,n_reps=1):
    return statistics.mean(episode(spec,theta,root_seed,r,method,depth,M) for r in range(n_reps))

def bootstrap_ci(x,seed):
    rng=random.Random(seed); n=len(x); means=[]
    for _ in range(BOOT): means.append(statistics.mean(x[rng.randrange(n)] for _ in range(n)))
    means.sort()
    return [means[int(.025*BOOT)],means[min(BOOT-1,int(.975*BOOT))]]

def signflip_p(x,seed):
    rng=random.Random(seed); obs=statistics.mean(x); ge=0
    for _ in range(BOOT):
        v=statistics.mean(z*(1 if rng.getrandbits(1) else -1) for z in x)
        if v>=obs: ge+=1
    return (ge+1)/(BOOT+1)

def main():
    started=time.time()
    roots=[x['seed'] for x in json.loads(SEED_FILE.read_text())['roots']]
    if len(roots)<64: raise RuntimeError('Need at least 64 declared development roots')
    tune,held=roots[:32],roots[32:64]
    # Tuning: identical root/agent/replication counts for every candidate configuration.
    tune_means={}
    for d in CONFIGS['expectimax_depths']:
        vals=[]
        for ag in AGENTS:
            for root in tune:
                th=theta_for(ag,derive_agent_seed(root,ag.agent_id))
                vals.extend(episode(ag,th,derive_agent_seed(root,ag.agent_id),r,'expectimax',depth=d)
                            for r in range(N_REPS_TUNE))
        tune_means[f'expectimax_d{d}']=statistics.mean(vals)
    for m in CONFIGS['posterior_trajectories_per_action']:
        vals=[]
        for ag in AGENTS:
            for root in tune:
                rs=derive_agent_seed(root,ag.agent_id); th=theta_for(ag,rs)
                vals.extend(episode(ag,th,rs,r,'posterior_sampled',M=m)/(reward_range(ag)*ag.horizon)
                            for r in range(N_REPS_TUNE))
        tune_means[f'posterior_M{m}']=statistics.mean(vals)
    dsel=max(CONFIGS['expectimax_depths'],key=lambda d:tune_means[f'expectimax_d{d}'])
    msel=max(CONFIGS['posterior_trajectories_per_action'],key=lambda m:tune_means[f'posterior_M{m}'])
    # Held-out development roots. Estimate conditional expected policy values by replication.
    records=[]
    for ag in AGENTS:
        oracle=ExactStatefulDP(ag).value(remaining=ag.horizon)
        scale=reward_range(ag)*ag.horizon
        for ri,root in enumerate(held):
            rs=derive_agent_seed(root,ag.agent_id); th=theta_for(ag,rs)
            means={}
            for method in ('B1','expectimax','posterior_sampled'):
                means[method]=conditional_mean(ag,th,rs,method,depth=dsel,M=msel,n_reps=N_REPS_GATE)
            regrets={k:(oracle-v)/scale for k,v in means.items()}
            records.append({'agent':ag.agent_id,'root_index':ri,'root_seed':root,
                'agent_root_seed':rs,'theta':list(th),'exact_bayes_adaptive_value':oracle,
                'scale_payoff_range_times_horizon':scale,'policy_expected_reward_mc':means,
                'normalized_regret_mc':regrets})
    summary={}
    for comp in ('B1','expectimax'):
        # Equal-weight average across agents within each latent-world root cluster.
        paired=[]
        for ri in range(len(held)):
            rr=[x for x in records if x['root_index']==ri]
            paired.append(statistics.mean([x['normalized_regret_mc'][comp]-x['normalized_regret_mc']['posterior_sampled'] for x in rr]))
        summary[comp]={'mean_improvement':statistics.mean(paired),
            'paired_seed_cluster_bootstrap_95_ci':bootstrap_ci(paired,seed64('bootstrap',comp)),
            'one_sided_signflip_p':signflip_p(paired,seed64('signflip',comp)),
            'positive_root_clusters':sum(v>0 for v in paired),'n_root_clusters':len(paired),
            'paired_cluster_improvements':paired}
    passed=all(v['mean_improvement']>=.02 and v['paired_seed_cluster_bootstrap_95_ci'][0]>0 and v['one_sided_signflip_p']<.05 for v in summary.values())
    out={'classification':'development_only_G1_stateful_v2_corrected_expected_value_evaluation',
      'design':'Each development root defines a latent theta world drawn once from the declared prior. For each method, repeated independent environment outcome streams estimate conditional expected policy return in that world. Root-level paired differences are bootstrapped; no single realized episode is mislabeled as expected regret.',
      'testbed':'Beta-Bernoulli contexts; probe cost+observation; invest cost+persistent investment state; harvest observation+state-dependent reward.',
      'agents':[{'agent_id':a.agent_id,'horizon':a.horizon,'priors':a.priors,'stake':a.stake,
       'probe_cost':a.probe_cost,'invest_cost':a.invest_cost,'uninvested_success_reward':a.uninvested_success_reward,
       'invested_success_reward':a.invested_success_reward,'learning_rate':a.learning_rate} for a in AGENTS],
      'seed_partition':{'tuning_roots':tune,'heldout_development_roots':held},
      'tuning':{'candidate_configs':CONFIGS,'mean_normalized_return':tune_means,'selected_expectimax_depth':dsel,
       'selected_posterior_trajectories_per_action':msel,'replications_per_root_agent_config':N_REPS_TUNE},
      'evaluation':{'replications_per_root_agent_method':N_REPS_GATE,'paired_seed_cluster_bootstrap_replicates':BOOT,
       'ci':'two-sided percentile 95%','one_sided_test':'paired cluster sign-flip randomization test, alpha=.05'},
      'gate_margin_delta_nec':.02,'gate_summaries':summary,'G1_pass':passed,
      'wall_time_seconds':time.time()-started,'records':records,
      'limitations':['Finite synthetic two-context Beta-Bernoulli family; not Arena-N asynchronous allocation.','Posterior-sampled planner uses a posterior-root-sampled latent world and fresh private posterior draws at every simulated replan; each private draw is solved by exact known-theta finite-horizon DP.','Monte Carlo policy values use eight independent observation replications per root; uncertainty from this inner evaluation is not separately nested in the root bootstrap.','Learning rate is explicit and applied as fractional conjugate pseudo-count update; it is fixed per agent and not tuned.']}
    OUT.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='records'},indent=2))
    print(f'OUTPUT={OUT}')

if __name__=='__main__': main()
