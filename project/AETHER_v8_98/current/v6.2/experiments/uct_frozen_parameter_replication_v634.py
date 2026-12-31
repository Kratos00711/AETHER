"""Independent-seed replication of v6.33 frozen exploration choices (v6.34).

No retuning: coefficients selected on v6.33 tuning worlds are frozen before
this fresh seed range. All three grid values are evaluated for context, but
only the previously selected value is the precommitted setting. Development
replication, not confirmatory evidence.
"""
from __future__ import annotations
import json, time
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
FROZEN={ (3,'correlated_gaussian'):float(np.sqrt(2.0)),
         (3,'uncorrelated_uniform'):0.5,
         (4,'correlated_gaussian'):2.0,
         (4,'uncorrelated_uniform'):0.5 }
FALLBACK='left'

def cfg(d,m):
    if m=='correlated_gaussian':
        return BanditTreeConfig(depth=d,reward_model=m,correlated_observation_noise_variance=0.1,rbf_length_scale=1.0)
    return BanditTreeConfig(depth=d,reward_model=m,uncorrelated_low=0.45,uncorrelated_high=0.55,uncorrelated_observation_noise_variance=0.01)

def keys(): return [(p,a) for p in ('0','1') for a in ('LEFT','RIGHT')]
def seed_world(d,mi,wi): return 73400000+d*100000+mi*10000+wi

def main():
    rows=[]; summaries=[]
    for d in DEPTHS:
      for mi,m in enumerate(MODELS):
        selected=FROZEN[(d,m)]
        for wi in range(WORLDS):
          env=sample_bandit_tree(cfg(d,m),seed_world(d,mi,wi))
          for ei,c in enumerate(GRID):
            for ki,key in enumerate(keys()):
              budget=4*(2**d)
              seed=83400000+d*1000000+mi*100000+wi*1000+ei*100+ki
              sampler=UCTLeafRolloutSampler(env,1,exploration=c,seed=seed)
              t0=time.perf_counter()
              obs=[sampler.sample(key) for _ in range(budget)]
              elapsed=time.perf_counter()-t0
              policy,diag=extract_uct_policy(sampler,key,fallback=FALLBACK,seed=seed+19)
              qstar=float(env.leaf_state_action_values(1)[key])
              pval=float(exact_frozen_policy_value(env,key,policy))
              terminal_bypass=sum(len(o.successor_state)==d for o in obs)
              rows.append({'depth':d,'reward_model':m,'world_index':wi,'world_seed':seed_world(d,mi,wi),
                'leaf_key':list(key),'exploration':float(c),'frozen_v633_choice':bool(c==selected),
                'budget_rollout_samples':budget,'tree_simulations':int(sampler.total_tree_simulations),
                'terminal_first_transition_bypasses':int(terminal_bypass),
                'tree_nodes_total':int(sum(len(t.nodes) for t in sampler._trees.values())),
                'tree_count':int(sampler.tree_count),'visited_states':int(diag['visited_states']),
                'fallback_states':int(diag['fallback_states']),'fallback_fraction':float(diag['fallback_fraction']),
                'policy_regret':float(qstar-pval),'search_wall_seconds':float(elapsed),
                'wall_seconds_per_rollout_sample':float(elapsed/budget)})
        # world-level aggregate prevents treating candidate actions as independent
        for c in GRID:
          cr=[r for r in rows if r['depth']==d and r['reward_model']==m and r['exploration']==c]
          wmeans=np.array([np.mean([r['policy_regret'] for r in cr if r['world_index']==wi]) for wi in range(WORLDS)])
          se=float(wmeans.std(ddof=1)/np.sqrt(WORLDS))
          summaries.append({'depth':d,'reward_model':m,'exploration':float(c),'frozen_v633_choice':bool(c==selected),
            'n_independent_worlds':WORLDS,'mean_world_averaged_policy_regret':float(wmeans.mean()),
            'sd_across_worlds':float(wmeans.std(ddof=1)),'se_across_worlds':se,
            'descriptive_95pct_normal_interval':[float(wmeans.mean()-1.96*se),float(wmeans.mean()+1.96*se)],
            'mean_tree_simulations_per_candidate':float(np.mean([r['tree_simulations'] for r in cr])),
            'mean_terminal_bypasses_per_candidate':float(np.mean([r['terminal_first_transition_bypasses'] for r in cr])),
            'mean_tree_nodes_per_candidate':float(np.mean([r['tree_nodes_total'] for r in cr])),
            'mean_wall_seconds_per_candidate':float(np.mean([r['search_wall_seconds'] for r in cr])),
            'mean_fallback_fraction':float(np.mean([r['fallback_fraction'] for r in cr]))})
    out={'experiment':'uct_frozen_parameter_replication_v6_34','classification':'development independent-seed replication; not confirmatory',
      'design':{'worlds_per_condition':WORLDS,'depths':list(DEPTHS),'reward_models':list(MODELS),'candidate_state_actions_per_world':4,
        'exploration_grid':list(GRID),'v633_frozen_choices':{f'{d}_{m}':v for (d,m),v in FROZEN.items()},
        'no_retuning':'v6.33 tuning choices copied unchanged; fresh deterministic seed range 73,400,000+; no v6.34 outcome used to alter choices',
        'rollout_budget':'4 * number of terminal arms per candidate; internal UCT simulations may be fewer due to terminal first-transition bypass',
        'fallback':FALLBACK,'evaluation':'exact latent-world policy regret for offline diagnosis only',
        'uncertainty':'aggregate four candidate regrets within each independent world, then descriptive across-world standard error and normal interval',
        'cost_ledger':'rollout samples, actual UCT simulations, terminal bypasses, node count, wall time; no byte-accurate memory or hardware-normalized cost claim',
        'limitations':'same benchmark family; small development replication; wall time machine dependent; selected parameter not reselected from fresh data; no confirmatory inference'},
      'summaries':summaries,'rows':rows}
    path=Path(__file__).resolve().parents[1]/'results'/'dev'/'uct_frozen_parameter_replication_v6_34.json'
    path.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'summaries':summaries,'records':len(rows)},indent=2))
if __name__=='__main__': main()
