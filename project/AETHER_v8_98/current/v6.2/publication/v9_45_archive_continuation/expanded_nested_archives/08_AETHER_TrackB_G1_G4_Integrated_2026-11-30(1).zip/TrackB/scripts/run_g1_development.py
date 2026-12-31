from __future__ import annotations
import json, math, random, statistics, sys, time, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from triage_b.arena_deep import AgentSpec, ArenaDeep, ExactBayesAdaptiveDP, b1_posterior_mean_greedy, depth_d_expectimax_action
from triage_b.posterior_sampling import posterior_sampled_planner_action

ROOT = Path(__file__).resolve().parents[1]
def agent_seed(root_seed, agent_id):
    digest = hashlib.sha256(agent_id.encode('utf-8')).digest()
    return root_seed ^ int.from_bytes(digest[:8], 'big')
seed_data = json.loads((ROOT/'configs/trackB/development_seed_roots.json').read_text())
roots = [x['seed'] for x in seed_data['roots']]
# Distinct, predeclared heterogeneous agents. Each is solved exactly at these horizons.
P = ((0.0,0.0,1.0),(0.0,0.0,1.0),(0.0,0.0,1.0))
agents = [
    AgentSpec('agent-low', 4, (1.0,1.0,1.0), P, 0.75),
    AgentSpec('agent-mid', 6, (0.7,0.7,0.7), P, 1.00),
    AgentSpec('agent-high', 8, (1.5,1.5,1.5), P, 1.35),
]

def eval_policy(spec, seed, policy, *, depth=1, trajectories=32):
    env = ArenaDeep(spec, seed=seed)
    pseed = seed ^ 0xA5A5A5A5A5A5A5A5
    while len(env.actions) < spec.horizon:
        rem = spec.horizon-len(env.actions)
        if policy == 'B1':
            a = b1_posterior_mean_greedy(spec, env.counts, rem)
        elif policy == 'expectimax':
            a = depth_d_expectimax_action(spec, env.counts, rem, depth)
        elif policy == 'posterior_sampled':
            a = posterior_sampled_planner_action(spec, env.counts, rem,
                    trajectories_per_action=trajectories,
                    seed=pseed + len(env.actions)*1000003)
        else: raise ValueError(policy)
        env.step(a)
    return env.result().reward

def bootstrap_ci(values, reps=10000, seed=101):
    # Paired root-cluster bootstrap for a scalar vector of per-root paired differences.
    rng = random.Random(seed); n=len(values); means=[]
    for _ in range(reps):
        means.append(sum(values[rng.randrange(n)] for _ in range(n))/n)
    means.sort()
    return [means[int(.025*reps)], means[int(.975*reps)]]

# 32 tuning roots, 32 held-out development roots. These remain development-only.
tune_roots, gate_roots = roots[:32], roots[32:]
# Fixed tuning budget: two expectimax depths and two simulation budgets.
tuning = {'expectimax_depths':[1,2], 'posterior_trajectories_per_action':[512,1024],
          'tuning_roots':32, 'heldout_development_roots':32}
# Select depth/budget on equal-weight macro reward over identical tuning roots.
tune_scores={}
for d in tuning['expectimax_depths']:
    vals=[]
    for ag in agents:
        for sd in tune_roots:
            vals.append(eval_policy(ag, agent_seed(sd, ag.agent_id), 'expectimax', depth=d))
    tune_scores[f'expectimax_depth_{d}']=sum(vals)/len(vals)
for m in tuning['posterior_trajectories_per_action']:
    vals=[]
    for ag in agents:
        for sd in tune_roots:
            vals.append(eval_policy(ag, agent_seed(sd, ag.agent_id), 'posterior_sampled', trajectories=m))
    tune_scores[f'posterior_sampled_M_{m}']=sum(vals)/len(vals)
selected_depth=max(tuning['expectimax_depths'], key=lambda d:tune_scores[f'expectimax_depth_{d}'])
selected_M=max(tuning['posterior_trajectories_per_action'], key=lambda m:tune_scores[f'posterior_sampled_M_{m}'])

# Gate evaluation: pair all methods on same root seed (same latent theta draw).
records=[]
for ai, ag in enumerate(agents):
    oracle=ExactBayesAdaptiveDP(ag).value()
    payoff_range=max(max(r) for r in ag.payoff)-min(min(r) for r in ag.payoff)
    scale=payoff_range*ag.horizon*ag.stake
    for ri, sd in enumerate(gate_roots):
        rewards={
          'B1':eval_policy(ag,agent_seed(sd,ag.agent_id),'B1'),
          'expectimax':eval_policy(ag,agent_seed(sd,ag.agent_id),'expectimax',depth=selected_depth),
          'posterior_sampled':eval_policy(ag,agent_seed(sd,ag.agent_id),'posterior_sampled',trajectories=selected_M),
        }
        regrets={k:(oracle-v)/scale for k,v in rewards.items()}
        records.append({'agent':ag.agent_id,'root_index':ri,'seed':sd,'oracle_value':oracle,
                        'rewards':rewards,'normalized_regret':regrets})
# Aggregate each root over agents equally; use positive improvement = comparator regret - planner regret.
root_improvements={}
for comp in ['B1','expectimax']:
    vals=[]
    for ri in range(len(gate_roots)):
        rs=[r for r in records if r['root_index']==ri]
        vals.append(sum(x['normalized_regret'][comp]-x['normalized_regret']['posterior_sampled'] for x in rs)/len(rs))
    root_improvements[comp]=vals
summaries={}
for comp, vals in root_improvements.items():
    summaries[comp]={'mean_improvement':statistics.mean(vals),'ci95_paired_cluster':bootstrap_ci(vals,seed=2026+(0 if comp=='B1' else 1)),
                     'clusters_positive':sum(x>0 for x in vals),'n_clusters':len(vals)}
# Gate requires point improvement >= .02 and CI lower bound >0 for both comparisons.
passed=all(x['mean_improvement']>=0.02 and x['ci95_paired_cluster'][0]>0 for x in summaries.values())
output={
 'classification':'development_only_pilot_not_a_G1_gate_run',
 'testbed':'Arena-Deep Bayesian contextual bandit core; K=3 response categories with reward only for category 2 (not binary)',
 'agents':[{'agent_id':a.agent_id,'horizon':a.horizon,'prior':a.prior,'stake':a.stake} for a in agents],
 'seed_partition':{'tuning_roots':tune_roots,'gate_roots':gate_roots},
 'tuning_budget':tuning,'tuning_scores_macro_mean_reward':tune_scores,
 'selected_expectimax_depth':selected_depth,'selected_posterior_trajectories_per_action':selected_M,
 'gate_margin_delta_nec':0.02,'gate_summaries':summaries,'G1_eligible':False, 'G1_gate_status':'NOT_RUN — required Arena-Deep stateful/probe/delayed-payoff features are not implemented', 'pilot_comparison_meets_numerical_rule':passed,
 'records':records,
 'limitations':['No persistent exogenous world state, explicit probe action, delayed-investment action, asynchronous readiness, or deadline semantics in this finite Bayesian bandit core.',
               'Expectimax depth tuned only over {1,2}; it is not claimed globally optimal.',
               'Posterior-sampled planner is a Monte Carlo root-action planner with Thompson-style contingent continuation, not canonical BAMCP.',
               'Evaluation shares latent-model seed across methods; environment transition randomness is paired by seed but action-dependent draw consumption means this is paired latent-world evaluation rather than strict common-random-number coupling.']
}
out=ROOT/'results/trackB/dev/g1_core_pilot_redesign2.json'
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(output,indent=2)+'\n')
print(json.dumps({k:v for k,v in output.items() if k not in ('records','seed_partition')},indent=2))
