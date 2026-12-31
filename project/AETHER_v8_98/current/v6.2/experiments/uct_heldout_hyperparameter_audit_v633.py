"""Train/held-out exploration tuning audit for persistent UCT (v6.33).

Exploration is selected only on tuning environments. The selected value is
then evaluated unchanged on disjoint held-out latent environments. Development
experiment only; no confirmatory claim or seed freeze.
"""
from __future__ import annotations
import json, time
from pathlib import Path
import numpy as np
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
from aether_v6.uct_rollout_sampler import UCTLeafRolloutSampler
from aether_v6.uct_policy_extraction import extract_uct_policy
from aether_v6.budgeted_frozen_policy import exact_frozen_policy_value

EXPLORATION = (0.5, float(np.sqrt(2.0)), 2.0)
MODELS = ('correlated_gaussian', 'uncorrelated_uniform')
DEPTHS = (3, 4)
TUNE_WORLDS = 8
HELDOUT_WORLDS = 16
FALLBACK = 'left'  # fixed before tuning; no held-out fallback selection

def make_cfg(depth, model):
    if model == 'correlated_gaussian':
        return BanditTreeConfig(depth=depth, reward_model=model,
            correlated_observation_noise_variance=0.1, rbf_length_scale=1.0)
    return BanditTreeConfig(depth=depth, reward_model=model,
        uncorrelated_low=0.45, uncorrelated_high=0.55,
        uncorrelated_observation_noise_variance=0.01)

def candidates():
    return [(p, a) for p in ('0','1') for a in ('LEFT','RIGHT')]

def world_seed(split, depth, mi, wi):
    base = 1337000 if split == 'tuning' else 2337000
    return base + depth*100000 + mi*10000 + wi

def run_candidate(env, depth, model, split, wi, key, exploration, ei):
    mi = MODELS.index(model)
    seed_base = (3400000 if split == 'tuning' else 4400000)
    seed = seed_base + depth*100000 + mi*10000 + wi*1000 + ei*100 + candidates().index(key)
    budget = 4 * (2**depth)
    sampler = UCTLeafRolloutSampler(env, 1, exploration=exploration, seed=seed)
    t0 = time.perf_counter()
    sampler.sample_many(key, budget)
    elapsed = time.perf_counter() - t0
    policy, diag = extract_uct_policy(sampler, key, fallback=FALLBACK, seed=seed+17)
    qstar = env.leaf_state_action_values(1)[key]
    policy_value = exact_frozen_policy_value(env, key, policy)
    return {'split':split, 'depth':depth, 'reward_model':model, 'world_index':wi,
      'world_seed':world_seed(split,depth,mi,wi), 'leaf_key':list(key),
      'exploration':float(exploration), 'budget_rollout_samples':budget,
      'policy_regret':float(qstar-policy_value), 'search_wall_seconds':elapsed,
      'tree_simulations':sampler.total_tree_simulations,
      'tree_nodes':sum(len(t.nodes) for t in sampler._trees.values()),
      'tree_count':sampler.tree_count, 'visited_states':diag['visited_states'],
      'fallback_states':diag['fallback_states'],
      'fallback_fraction':diag['fallback_fraction']}

def mean(xs): return float(np.mean(xs)) if xs else None

def select_exploration(tuning_regrets):
    """Select by tuning-only mean regret; ties go to smaller coefficient."""
    if not tuning_regrets or any(not vals for vals in tuning_regrets.values()):
        raise ValueError('each candidate coefficient needs tuning observations')
    return min(tuning_regrets, key=lambda c: (mean(tuning_regrets[c]), c))

def main():
    rows=[]; tuning_summary=[]; heldout_summary=[]; selections=[]
    for depth in DEPTHS:
      for mi, model in enumerate(MODELS):
        tune_rows=[]
        for wi in range(TUNE_WORLDS):
          env=sample_bandit_tree(make_cfg(depth,model),world_seed('tuning',depth,mi,wi))
          for ei, exploration in enumerate(EXPLORATION):
            for key in candidates():
              r=run_candidate(env,depth,model,'tuning',wi,key,exploration,ei)
              rows.append(r); tune_rows.append(r)
        by_c={c:[r['policy_regret'] for r in tune_rows if r['exploration']==c] for c in EXPLORATION}
        tune_means={str(c):mean(v) for c,v in by_c.items()}
        # deterministic tie-break: smaller exploration coefficient
        selected=select_exploration(by_c)
        selections.append({'depth':depth,'reward_model':model,
          'selected_exploration':float(selected),'tuning_mean_regret_by_exploration':tune_means,
          'selection_rule':'minimum mean exact policy regret over tuning worlds and candidate state-actions; tie-break smaller coefficient'})
        for c in EXPLORATION:
          tuning_summary.append({'depth':depth,'reward_model':model,'exploration':float(c),
            'n_worlds':TUNE_WORLDS,'n_candidate_rows':len(by_c[c]),'mean_policy_regret':mean(by_c[c])})
        # Held-out evaluation: run every candidate exploration to report the curve,
        # but only the preselected coefficient is designated as selected.
        held_rows=[]
        for wi in range(HELDOUT_WORLDS):
          env=sample_bandit_tree(make_cfg(depth,model),world_seed('heldout',depth,mi,wi))
          for ei,c in enumerate(EXPLORATION):
            for key in candidates():
              r=run_candidate(env,depth,model,'heldout',wi,key,c,ei)
              rows.append(r); held_rows.append(r)
        for c in EXPLORATION:
          cr=[r for r in held_rows if r['exploration']==c]
          # First aggregate candidates within each independent world, then compute
          # uncertainty across worlds (not treating 4 candidates as independent).
          world_means=[mean([r['policy_regret'] for r in cr if r['world_index']==wi]) for wi in range(HELDOUT_WORLDS)]
          x=np.asarray(world_means,dtype=float); se=float(x.std(ddof=1)/np.sqrt(len(x)))
          heldout_summary.append({'depth':depth,'reward_model':model,'exploration':float(c),
            'selected_on_tuning_split':bool(c==selected),'n_heldout_worlds':HELDOUT_WORLDS,
            'mean_world_averaged_policy_regret':float(x.mean()),'sd_across_worlds':float(x.std(ddof=1)),
            'se_across_worlds':se,'descriptive_95pct_normal_interval':[float(x.mean()-1.96*se),float(x.mean()+1.96*se)],
            'mean_search_wall_seconds_per_candidate':mean([r['search_wall_seconds'] for r in cr]),
            'mean_tree_nodes':mean([r['tree_nodes'] for r in cr]),
            'mean_fallback_fraction':mean([r['fallback_fraction'] for r in cr])})
    out={'experiment':'uct_heldout_hyperparameter_audit_v6_33',
      'classification':'development diagnostic; not confirmatory',
      'design':{'depths':list(DEPTHS),'reward_models':list(MODELS),
       'tuning_worlds_per_condition':TUNE_WORLDS,'heldout_worlds_per_condition':HELDOUT_WORLDS,
       'candidate_state_actions_per_world':4,'exploration_grid':list(EXPLORATION),
       'budget_per_candidate':'4 * number of terminal arms in rollout samples (not necessarily UCT tree simulations; terminal first transitions bypass the tree)',
       'fallback':FALLBACK,'heldout_split':'disjoint deterministic seed range; no heldout data used for selection',
       'selection':'minimum tuning-split mean exact policy regret; deterministic smaller-c tie-break',
       'uncertainty':'aggregate four candidate regrets within each world, then compute descriptive across-world SE and normal interval',
       'cost':'perf_counter wall time and tree-node count; machine-load dependent; not a canonical matched-cost benchmark',
       'limitations':'small development grid; same benchmark family for tuning and heldout; exploration values only; interval is descriptive; policy regret uses latent environment oracle for offline evaluation only'},
      'selections':selections,'tuning_summary':tuning_summary,'heldout_summary':heldout_summary,'rows':rows}
    path=Path(__file__).resolve().parents[1]/'results'/'dev'/'uct_heldout_hyperparameter_audit_v6_33.json'
    path.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'selections':selections,'heldout_summary':heldout_summary},indent=2))
if __name__=='__main__': main()
