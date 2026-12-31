"""Nested world/replicate variance decomposition for UCT policy extraction (v6.35).

Development diagnostic only. No parameter selection or confirmatory inference.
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
DEPTHS=(3,4)
WORLDS=24
REPLICATES=4
FALLBACK='left'

def cfg(d,m):
    if m=='correlated_gaussian':
        return BanditTreeConfig(depth=d,reward_model=m,correlated_observation_noise_variance=0.1,rbf_length_scale=1.0)
    return BanditTreeConfig(depth=d,reward_model=m,uncorrelated_low=0.45,uncorrelated_high=0.55,uncorrelated_observation_noise_variance=0.01)

def keys(): return [(p,a) for p in ('0','1') for a in ('LEFT','RIGHT')]
def world_seed(d,mi,wi): return 93500000+d*100000+mi*10000+wi
def rep_seed(d,mi,wi,ci,ki,ri): return 103500000+d*10000000+mi*1000000+wi*10000+ci*1000+ki*100+ri

def main():
    rows=[]; world_rep=[]; policy_maps={}
    started=time.perf_counter()
    for d in DEPTHS:
      for mi,m in enumerate(MODELS):
        for wi in range(WORLDS):
          env=sample_bandit_tree(cfg(d,m),world_seed(d,mi,wi))
          qvals=env.leaf_state_action_values(1)
          for ci,c in enumerate(GRID):
            for ri in range(REPLICATES):
              regrets=[]; per_key=[]
              for ki,key in enumerate(keys()):
                budget=4*(2**d)
                seed=rep_seed(d,mi,wi,ci,ki,ri)
                sampler=UCTLeafRolloutSampler(env,1,exploration=c,seed=seed)
                t0=time.perf_counter()
                obs=[sampler.sample(key) for _ in range(budget)]
                elapsed=time.perf_counter()-t0
                policy,diag=extract_uct_policy(sampler,key,fallback=FALLBACK,seed=seed+19)
                pval=float(exact_frozen_policy_value(env,key,policy))
                regret=float(qvals[key]-pval)
                regrets.append(regret); per_key.append(regret)
                policy_maps[(d,m,wi,c,ri,key)]=policy
                rows.append({'depth':d,'reward_model':m,'world_index':wi,'replicate':ri,'exploration':c,
                  'leaf_key':list(key),'rollout_budget':budget,'tree_simulations':int(sampler.total_tree_simulations),
                  'terminal_first_transition_bypasses':int(sum(len(o.successor_state)==d for o in obs)),
                  'tree_nodes_total':int(sum(len(t.nodes) for t in sampler._trees.values())),
                  'fallback_fraction':float(diag['fallback_fraction']),'policy_regret':regret,
                  'search_wall_seconds':float(elapsed)})
              world_rep.append({'depth':d,'reward_model':m,'world_index':wi,'replicate':ri,'exploration':c,
                'mean_four_candidate_regret':float(np.mean(regrets))})
    summaries=[]
    for d in DEPTHS:
      for m in MODELS:
       for c in GRID:
        vals=np.array([[x['mean_four_candidate_regret'] for x in world_rep if x['depth']==d and x['reward_model']==m and x['exploration']==c and x['world_index']==wi and x['replicate']==ri] for wi in range(WORLDS) for ri in range(REPLICATES)]).reshape(WORLDS,REPLICATES)
        world_means=vals.mean(axis=1)
        within=np.mean(np.var(vals,axis=1,ddof=1))
        between=float(np.var(world_means,ddof=1))
        total=float(np.var(vals.reshape(-1),ddof=1))
        # Fraction of total observed variance associated with between-world means;
        # descriptive method-of-moments component, clipped only for reporting.
        between_component=max(0.0,between-within/REPLICATES)
        denom=between_component+within
        summaries.append({'depth':d,'reward_model':m,'exploration':c,'n_worlds':WORLDS,'replicates_per_world':REPLICATES,
          'grand_mean_regret':float(vals.mean()),'between_world_sd_of_world_means':float(np.sqrt(between)),
          'mean_within_world_replicate_variance':float(within),'pooled_observed_sd':float(np.sqrt(total)),
          'estimated_between_world_variance_component':float(between_component),
          'descriptive_between_component_fraction':float(between_component/denom) if denom>0 else None,
          'mean_world_level_se':float(world_means.std(ddof=1)/np.sqrt(WORLDS)),
          'mean_tree_simulations_per_candidate':float(np.mean([r['tree_simulations'] for r in rows if r['depth']==d and r['reward_model']==m and r['exploration']==c])),
          'mean_wall_seconds_per_candidate':float(np.mean([r['search_wall_seconds'] for r in rows if r['depth']==d and r['reward_model']==m and r['exploration']==c]))})
    # Pairwise policy disagreement across independent search streams, same world/key.
    disagreements=[]
    for d in DEPTHS:
      for m in MODELS:
       for c in GRID:
        rates=[]
        for wi in range(WORLDS):
         for key in keys():
          maps=[policy_maps[(d,m,wi,c,ri,key)] for ri in range(REPLICATES)]
          states=set.intersection(*(set(p) for p in maps)) if maps else set()
          if states:
           pairs=list(itertools.combinations(range(REPLICATES),2))
           rates.extend(sum(maps[i][s]!=maps[j][s] for s in states)/len(states) for i,j in pairs)
        disagreements.append({'depth':d,'reward_model':m,'exploration':c,'mean_pairwise_state_action_disagreement':float(np.mean(rates)) if rates else None,'n_world_key_pair_comparisons':len(rates)})
    out={'experiment':'uct_variance_decomposition_v6_35','classification':'development nested variance diagnostic; not confirmatory; no retuning',
      'design':{'worlds_per_condition':WORLDS,'independent_search_replicates_per_world':REPLICATES,'depths':list(DEPTHS),'reward_models':list(MODELS),'exploration_grid':list(GRID),'candidate_state_actions_per_world':4,
        'rollout_budget_per_candidate':'4 * number of terminal arms','frozen_policy_fallback':FALLBACK,
        'seed_policy':'new deterministic world and search-stream seed ranges beginning 93,500,000 and 103,500,000; separate world latent seeds from replicate search seeds',
        'variance_decomposition':'aggregate four candidate regrets within each world/replicate; estimate within-world replicate variance and between-world component by balanced nested method of moments; descriptive only',
        'policy_stability':'pairwise fraction of common represented states with different extracted actions across independent search replicates in the same world',
        'limitations':'24 worlds and 4 replicates are development scale; component estimates noisy; latent-world exact policy regret is offline diagnostic; no inferential or canonical-baseline claim'},
      'summaries':summaries,'policy_disagreement':disagreements,'world_replicate_records':world_rep,'candidate_records':rows,
      'elapsed_seconds':float(time.perf_counter()-started)}
    path=Path(__file__).resolve().parents[1]/'results'/'dev'/'uct_variance_decomposition_v6_35.json'
    path.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'summaries':summaries,'policy_disagreement':disagreements,'candidate_records':len(rows),'elapsed_seconds':out['elapsed_seconds']},indent=2))
if __name__=='__main__': main()
