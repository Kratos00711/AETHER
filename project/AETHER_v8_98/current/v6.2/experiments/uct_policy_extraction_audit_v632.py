"""UCT policy-extraction fallback, exploration and cost audit (v6.32)."""
from __future__ import annotations
import json, time
from pathlib import Path
import numpy as np
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
from aether_v6.budgeted_frozen_policy import exact_frozen_policy_value
from aether_v6.uct_rollout_sampler import UCTLeafRolloutSampler
from aether_v6.uct_policy_extraction import extract_uct_policy


def cfg(depth, model):
    if model == 'correlated_gaussian':
        return BanditTreeConfig(depth=depth, reward_model=model,
            correlated_observation_noise_variance=0.1, rbf_length_scale=1.0)
    return BanditTreeConfig(depth=depth, reward_model=model,
        uncorrelated_low=0.45, uncorrelated_high=0.55,
        uncorrelated_observation_noise_variance=0.01)


def main():
    worlds = 6
    exploration_values = (0.5, float(np.sqrt(2.0)), 2.0)
    fallbacks = ('left', 'right', 'random')
    rows = []
    for depth in (3, 4):
      budget = 4 * (2**depth)
      for mi, model in enumerate(('correlated_gaussian', 'uncorrelated_uniform')):
       for wi in range(worlds):
        wseed = 932000 + depth*10000 + mi*1000 + wi
        env = sample_bandit_tree(cfg(depth, model), wseed)
        qstar = env.leaf_state_action_values(1)
        for prefix in ('0','1'):
         for action in ('LEFT','RIGHT'):
          key = (prefix, action)
          for ei, exploration in enumerate(exploration_values):
           t0 = time.perf_counter()
           sampler = UCTLeafRolloutSampler(env, 1, exploration=exploration,
               seed=940000 + depth*100000 + mi*10000 + wi*1000 + ei*100)
           sampler.sample_many(key, budget)
           search_seconds = time.perf_counter() - t0
           for fi, fallback in enumerate(fallbacks):
            policy, diag = extract_uct_policy(sampler, key, fallback=fallback,
                seed=950000 + depth*100000 + mi*10000 + wi*1000 + ei*100 + fi)
            value = exact_frozen_policy_value(env, key, policy)
            rows.append({'depth':depth,'reward_model':model,'world':wi,
              'world_seed':wseed,'leaf_key':[prefix,action],
              'budget_per_candidate':budget,'exploration':exploration,
              'fallback':fallback,'policy_regret':float(qstar[key]-value),
              'fallback_fraction':diag['fallback_fraction'],
              'visited_states':diag['visited_states'],
              'fallback_states':diag['fallback_states'],
              'tree_simulations':sampler.total_tree_simulations,
              'tree_nodes':sum(len(t.nodes) for t in sampler._trees.values()),
              'search_wall_seconds':search_seconds,
              'tree_count':sampler.tree_count})
    summary=[]
    for depth in (3,4):
     for model in ('correlated_gaussian','uncorrelated_uniform'):
      for exploration in exploration_values:
       for fallback in fallbacks:
        x=[r for r in rows if r['depth']==depth and r['reward_model']==model
           and r['exploration']==exploration and r['fallback']==fallback]
        summary.append({'depth':depth,'reward_model':model,'exploration':exploration,
          'fallback':fallback,'n_candidate_worlds':len(x),
          'mean_policy_regret':float(np.mean([r['policy_regret'] for r in x])),
          'median_policy_regret':float(np.median([r['policy_regret'] for r in x])),
          'mean_fallback_fraction':float(np.mean([r['fallback_fraction'] for r in x])),
          'mean_search_wall_seconds':float(np.mean([r['search_wall_seconds'] for r in x])),
          'mean_tree_nodes':float(np.mean([r['tree_nodes'] for r in x]))})
    out={'experiment':'uct_policy_extraction_audit_v6_32',
      'classification':'development diagnostic; not confirmatory',
      'design':{'worlds_per_condition':worlds,'depths':[3,4],
       'reward_models':['correlated_gaussian','uncorrelated_uniform'],
       'budget':'4 * number of terminal arms per candidate state-action',
       'exploration_values':list(exploration_values),'fallbacks':list(fallbacks),
       'evaluation':'exact dynamic-programming value of extracted deterministic policy in the same latent environment',
       'timing':'wall-clock search duration measured with perf_counter; machine-load dependent and not a cross-method benchmark',
       'limitations':'small development sample; exploration grid is diagnostic and not selected on a held-out tuning split; one UCT run shared across fallback variants; policy extraction exact-value evaluation uses known latent environment only for audit'} ,
      'summary':summary,'rows':rows}
    outpath=Path(__file__).resolve().parents[1]/'results'/'dev'/'uct_policy_extraction_audit_v6_32.json'
    outpath.write_text(json.dumps(out,indent=2)+'\n')
    for s in summary: print(s)

if __name__=='__main__': main()
