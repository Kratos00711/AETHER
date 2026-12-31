"""v6.40: per-state UCT visitation instrumentation and disagreement decomposition.

Replays the v6.37 deterministic seed design unchanged. Development analysis only;
no tuning, confirmatory claims, or parameter selection.
"""
from __future__ import annotations
import itertools, json, time
from pathlib import Path
import numpy as np
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
from aether_v6.uct_rollout_sampler import UCTLeafRolloutSampler
from aether_v6.uct_policy_extraction import extract_uct_policy
from aether_v6.budgeted_frozen_policy import exact_frozen_policy_value

GRID=(0.5,float(np.sqrt(2.0)),2.0)
MODELS=('correlated_gaussian','uncorrelated_uniform')
DEPTHS=(3,4); WORLDS=48; REPLICATES=8; FALLBACK='left'; BOOTSTRAPS=5000

def cfg(d,m):
    if m=='correlated_gaussian':
        return BanditTreeConfig(depth=d,reward_model=m,correlated_observation_noise_variance=0.1,rbf_length_scale=1.0)
    return BanditTreeConfig(depth=d,reward_model=m,uncorrelated_low=0.45,uncorrelated_high=0.55,uncorrelated_observation_noise_variance=0.01)
def keys(): return [(p,a) for p in ('0','1') for a in ('LEFT','RIGHT')]
def world_seed(d,mi,wi): return 93700000+d*100000+mi*10000+wi
def rep_seed(d,mi,wi,ci,ki,ri): return 107370000+d*10000000+mi*1000000+wi*10000+ci*1000+ki*100+ri

def corr(x,y):
    if np.std(x)==0 or np.std(y)==0: return None
    return float(np.corrcoef(x,y)[0,1])
def boot_corr_ci(x,y,seed):
    rng=np.random.default_rng(seed); n=len(x); vals=[]
    for _ in range(BOOTSTRAPS):
        ix=rng.integers(0,n,n); z=corr(x[ix],y[ix])
        if z is not None: vals.append(z)
    return [float(np.quantile(vals,.025)),float(np.quantile(vals,.975))] if vals else [None,None]
def boot_slope_ci(x,y,seed):
    rng=np.random.default_rng(seed); n=len(x); vals=[]
    for _ in range(BOOTSTRAPS):
        ix=rng.integers(0,n,n); xx=x[ix]; yy=y[ix]
        if np.var(xx)>1e-15: vals.append(float(np.cov(xx,yy,ddof=0)[0,1]/np.var(xx)))
    return [float(np.quantile(vals,.025)),float(np.quantile(vals,.975))] if vals else [None,None]

def main():
    started=time.perf_counter(); rows=[]; maps=[]; worldrep=[]; summaries=[]; relations=[]
    for d in DEPTHS:
      for mi,m in enumerate(MODELS):
       for wi in range(WORLDS):
        env=sample_bandit_tree(cfg(d,m),world_seed(d,mi,wi)); qvals=env.leaf_state_action_values(1)
        for ci,c in enumerate(GRID):
         rep_regrets=[]
         rep_disagreements=[]
         for ri in range(REPLICATES):
          regrets=[]; candidate_maps=[]
          for ki,key in enumerate(keys()):
           budget=4*(2**d); seed=rep_seed(d,mi,wi,ci,ki,ri)
           sampler=UCTLeafRolloutSampler(env,1,exploration=c,seed=seed)
           t0=time.perf_counter(); obs=[sampler.sample(key) for _ in range(budget)]; elapsed=time.perf_counter()-t0
           policy,diag=extract_uct_policy(sampler,key,fallback=FALLBACK,seed=seed+19)
           pval=float(exact_frozen_policy_value(env,key,policy)); regret=float(qvals[key]-pval); regrets.append(regret)
           pmap={str(s):str(a) for s,a in sorted(policy.items())}
           candidate_maps.append(pmap)
           rows.append({'depth':d,'reward_model':m,'world_index':wi,'replicate':ri,'exploration':c,'leaf_key':list(key),
             'rollout_budget':budget,'tree_simulations':int(sampler.total_tree_simulations),
             'terminal_first_transition_bypasses':int(sum(len(o.successor_state)==d for o in obs)),
             'tree_nodes_total':int(sum(len(t.nodes) for t in sampler._trees.values())),
             'fallback_fraction':float(diag['fallback_fraction']),'represented_states':int(diag['represented_states']),
             'visited_states':int(diag['visited_states']),'visited_state_fraction':float(diag['visited_states']/max(1,diag['expected_reachable_states'])),'visited_state_keys':diag['visited_state_keys'],
             'state_visit_counts':diag['state_visit_counts'],'policy_regret':regret,'search_wall_seconds':float(elapsed)})
           maps.append({'depth':d,'reward_model':m,'world_index':wi,'replicate':ri,'exploration':c,'leaf_key':list(key),'policy':pmap,
                       'visited_state_keys':diag['visited_state_keys'],'state_visit_counts':diag['state_visit_counts'],
                       'fallback_state_keys':sorted(set(pmap)-set(diag['visited_state_keys']))})
          rep_mean=float(np.mean(regrets)); rep_regrets.append(rep_mean)
          worldrep.append({'depth':d,'reward_model':m,'world_index':wi,'replicate':ri,'exploration':c,'mean_four_candidate_regret':rep_mean})
         # within-world disagreement: pairwise across replicate policies, per leaf key, over common represented states
         maps_by_rep=[]
         for ri in range(REPLICATES):
          maps_by_rep.append([x for x in maps if x['depth']==d and x['reward_model']==m and x['world_index']==wi and x['exploration']==c and x['replicate']==ri])
         pair_common_rates=[]; pair_full_rates=[]; pair_common_counts=[]
         pair_one_sided=[]; pair_both_fallback=[]; pair_fallback_disagreement=[]
         for i,j in itertools.combinations(range(REPLICATES),2):
          for ki in range(4):
           ma=maps_by_rep[i][ki]; mb=maps_by_rep[j][ki]
           a,b=ma['policy'],mb['policy']
           va,vb=set(ma['visited_state_keys']),set(mb['visited_state_keys'])
           common=sorted(va & vb); one_sided=sorted(va ^ vb)
           both_fallback=sorted((set(a)&set(b))-va-vb)
           if common:
            pair_common_rates.append(sum(a[s]!=b[s] for s in common)/len(common))
            pair_common_counts.append(len(common))
           union=sorted(set(a)&set(b))
           pair_full_rates.append(sum(a[s]!=b[s] for s in union)/len(union) if union else np.nan)
           pair_one_sided.append(len(one_sided))
           pair_both_fallback.append(len(both_fallback))
           pair_fallback_disagreement.append(sum(a[s]!=b[s] for s in both_fallback)/len(both_fallback) if both_fallback else 0.0)
         rep_disagreements.append(float(np.nanmean(pair_full_rates)) if pair_full_rates else None)
         world_rows=[x for x in worldrep if x['depth']==d and x['reward_model']==m and x['world_index']==wi and x['exploration']==c]
         world_rows_mean=float(np.mean([x['mean_four_candidate_regret'] for x in world_rows]))
         summaries.append({'depth':d,'reward_model':m,'world_index':wi,'exploration':c,
           'world_mean_regret':world_rows_mean,
           'common_visited_state_disagreement':float(np.mean(pair_common_rates)) if pair_common_rates else None,
           'full_map_disagreement':float(np.nanmean(pair_full_rates)) if pair_full_rates else None,
           'mean_common_visited_states_per_pair_candidate':float(np.mean(pair_common_counts)) if pair_common_counts else 0.0,
           'mean_one_sided_visited_states_per_pair_candidate':float(np.mean(pair_one_sided)),
           'mean_both_fallback_states_per_pair_candidate':float(np.mean(pair_both_fallback)),
           'both_fallback_action_disagreement':float(np.mean(pair_fallback_disagreement))})
    # condition-level relationship, bootstrap independent worlds as clusters
    for d in DEPTHS:
     for m in MODELS:
      for c in GRID:
       z=[x for x in summaries if x['depth']==d and x['reward_model']==m and x['exploration']==c]
       x=np.array([r['world_mean_regret'] for r in z],float)
       y=np.array([r['common_visited_state_disagreement'] for r in z],float)
       yfull=np.array([r['full_map_disagreement'] for r in z],float)
       yone=np.array([r['mean_one_sided_visited_states_per_pair_candidate'] for r in z],float)
       yfb=np.array([r['both_fallback_action_disagreement'] for r in z],float)
       seed=63800000+d*100000+MODELS.index(m)*10000+GRID.index(c)*100
       relations.append({'depth':d,'reward_model':m,'exploration':c,'n_independent_worlds':len(x),
         'pearson_r_common_visited':corr(x,y),'pearson_r_common_visited_world_bootstrap_95pct_ci':boot_corr_ci(x,y,seed),
         'pearson_r_full_map':corr(x,yfull),'pearson_r_one_sided_visit_count':corr(x,yone),
         'pearson_r_both_fallback_disagreement':corr(x,yfb),
         'slope_regret_per_unit_disagreement':float(np.cov(y,x,ddof=0)[0,1]/np.var(y)) if np.var(y)>1e-15 else None,
         'slope_world_bootstrap_95pct_ci':boot_slope_ci(y,x,seed+1),
         'mean_world_regret':float(x.mean()),'mean_common_visited_disagreement':float(np.nanmean(y)),
         'mean_full_map_disagreement':float(np.nanmean(yfull)),
         'mean_one_sided_visited_states':float(np.mean(yone)),
         'mean_both_fallback_action_disagreement':float(np.mean(yfb)),
         'interpretation':'exploratory association; world-cluster bootstrap; not causal'})
    out={'experiment':'uct_policy_visitation_instrumentation_v6_40','classification':'development replay of v6.37 seed design; complete policy maps serialized; no retuning; not confirmatory',
      'design':{'worlds_per_condition':WORLDS,'independent_search_replicates_per_world':REPLICATES,'depths':list(DEPTHS),'reward_models':list(MODELS),'exploration_grid':list(GRID),'candidate_state_actions_per_world':4,'fallback':FALLBACK,
       'seeds':'identical deterministic v6.37 world and search seed functions; this is a reproducibility replay, not an independent replication',
       'policy_map_semantics':'state-to-action mappings extracted from each UCT search; includes explicit fallback decisions; maps retained for each world, replicate, coefficient, and candidate leaf',
       'disagreement':'decomposes pairwise policy disagreement into states visited by both runs, full represented maps, one-sided visited states, and states unvisited by both; world summaries average over four candidate leaves before association analysis',
       'uncertainty':'5,000 nonparametric bootstrap draws resampling independent worlds; percentile 95% intervals; no multiplicity adjustment',
       'limitations':'development replay using the v6.37 deterministic seed design; not independent replication; associations are not causal; fallback action is fixed LEFT; no claim of canonical UCT fidelity'},
      'joint_relationships':relations,'world_condition_records':summaries,'world_replicate_records':worldrep,'candidate_records':rows,'policy_map_records':maps,'elapsed_seconds':float(time.perf_counter()-started)}
    p=Path(__file__).resolve().parents[1]/'results'/'dev'/'uct_policy_visitation_instrumentation_v6_40.json'; p.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'joint_relationships':relations,'candidate_records':len(rows),'policy_maps':len(maps),'elapsed_seconds':out['elapsed_seconds']},indent=2))
if __name__=='__main__': main()
