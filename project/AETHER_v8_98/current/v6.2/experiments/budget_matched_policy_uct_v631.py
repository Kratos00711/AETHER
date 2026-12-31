"""Budget-matched frozen-policy vs persistent UCT audit (v6.31).

Each candidate state-action gets B terminal reward observations for training/search.
Frozen policies use either balanced-random or policy-disagreement arm allocation;
UCT uses B persistent-tree simulations. All policies are evaluated on disjoint
held-out streams. Development diagnostic only; not confirmatory.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
from aether_v6.budgeted_frozen_policy import (
    train_budgeted_frozen_policy, exact_frozen_policy_value)
from aether_v6.frozen_policy import evaluate_frozen_policy
from aether_v6.uct_rollout_sampler import UCTLeafRolloutSampler


def make_cfg(depth, model):
    if model == 'correlated_gaussian':
        return BanditTreeConfig(depth=depth, reward_model=model,
            correlated_observation_noise_variance=0.1, rbf_length_scale=1.0)
    return BanditTreeConfig(depth=depth, reward_model=model,
        uncorrelated_low=0.45, uncorrelated_high=0.55,
        uncorrelated_observation_noise_variance=0.01)


def extract_uct_policy(sampler, leaf_key):
    prefix, action = leaf_key
    p = sampler.env.config.correct_transition_probability
    first = '0' if action == 'LEFT' else '1'
    other = '1' if first == '0' else '0'
    successors = (prefix+first, prefix+other)
    policy = {}
    for (successor, remaining), tree in sampler._trees.items():
        if successor not in successors:
            continue
        for state_len in range(len(successor), sampler.env.config.depth):
            # Only states reachable below this successor are represented in this tree.
            for state, rem in list(tree.nodes):
                if rem != sampler.env.config.depth-len(state) or len(state) != state_len:
                    continue
                node = tree.nodes[(state, rem)]
                valid = [a for a in node.actions if node.action_visits[a] > 0]
                if valid:
                    policy[state] = max(valid, key=lambda a: node.action_value_sum[a]/node.action_visits[a])
    # Deterministic fallback for states not reached by finite UCT budget.
    for d in range(sampler.env.config.depth):
        for i in range(2**d):
            s = format(i, f'0{d}b') if d else ''
            policy.setdefault(s, 'LEFT')
    return policy


def main():
    worlds, eval_samples = 8, 512
    depths, models = (3, 4), ('correlated_gaussian', 'uncorrelated_uniform')
    rows = []
    for depth in depths:
      n_arms = 2**depth
      budgets = (2*n_arms, 4*n_arms)
      for mi, model in enumerate(models):
        for wi in range(worlds):
          world_seed = 831000 + depth*100000 + mi*10000 + wi
          env = sample_bandit_tree(make_cfg(depth, model), world_seed)
          truth = env.leaf_state_action_values(1)
          for prefix in ('0','1'):
            for action in ('LEFT','RIGHT'):
              key = (prefix, action)
              for budget in budgets:
                for ai, allocation in enumerate(('balanced_random','policy_disagreement')):
                  train_seed = 840000 + depth*100000 + mi*10000 + wi*1000 + budget*10 + ai
                  policy, estimates, counts = train_budgeted_frozen_policy(env, budget, train_seed, allocation)
                  eval_seed = 850000 + depth*100000 + mi*10000 + wi*1000 + budget*10 + ai
                  values = evaluate_frozen_policy(env, key, policy, eval_samples, eval_seed, False)
                  exact_value = exact_frozen_policy_value(env, key, policy)
                  rows.append({'depth':depth,'reward_model':model,'world':wi,'world_seed':world_seed,
                    'leaf_key':[prefix,action],'budget_terminal_observations':budget,
                    'method':allocation,'training_seed':train_seed,'evaluation_seed':eval_seed,
                    'allocation_counts':counts.tolist(),'policy_regret':float(truth[key]-exact_value),
                    'rollout_empirical_mean':float(values.mean()),
                    'rollout_mean_bias':float(values.mean()-truth[key]),
                    'rollout_mc_error_vs_exact_policy':float(values.mean()-exact_value),
                    'training_estimate_rmse':float(np.sqrt(np.mean((estimates-env.arm_means)**2)))})
                # UCT receives the same B simulations / terminal reward observations.
                uct_seed = 860000 + depth*100000 + mi*10000 + wi*1000 + budget*10
                sampler = UCTLeafRolloutSampler(env, 1, exploration=0.5, seed=uct_seed)
                sampler.sample_many(key, budget)
                upolicy = extract_uct_policy(sampler, key)
                uvalues = evaluate_frozen_policy(env, key, upolicy, eval_samples, uct_seed+3000000, False)
                uexact = exact_frozen_policy_value(env, key, upolicy)
                rows.append({'depth':depth,'reward_model':model,'world':wi,'world_seed':world_seed,
                  'leaf_key':[prefix,action],'budget_terminal_observations':budget,
                  'method':'persistent_uct_extracted_policy','training_seed':uct_seed,
                  'evaluation_seed':uct_seed+3000000,'uct_simulations':sampler.total_tree_simulations,
                  'uct_tree_count':sampler.tree_count,'policy_regret':float(truth[key]-uexact),
                  'rollout_empirical_mean':float(uvalues.mean()),
                  'rollout_mean_bias':float(uvalues.mean()-truth[key]),
                  'rollout_mc_error_vs_exact_policy':float(uvalues.mean()-uexact)})
    summaries=[]
    for depth in depths:
      for model in models:
        for budget in (2*(2**depth),4*(2**depth)):
          subset=[r for r in rows if r['depth']==depth and r['reward_model']==model and r['budget_terminal_observations']==budget]
          for method in ('balanced_random','policy_disagreement','persistent_uct_extracted_policy'):
            vals=[r for r in subset if r['method']==method]
            summaries.append({'depth':depth,'reward_model':model,'budget':budget,'method':method,
              'candidate_world_rows':len(vals),
              'mean_policy_regret':float(np.mean([r['policy_regret'] for r in vals])),
              'mean_absolute_rollout_bias':float(np.mean(np.abs([r['rollout_mean_bias'] for r in vals]))),
              'mean_signed_rollout_bias':float(np.mean([r['rollout_mean_bias'] for r in vals]))})
    out={'experiment':'budget_matched_policy_uct_v6_31','classification':'development diagnostic; not confirmatory',
      'design':{'depths':list(depths),'reward_models':list(models),'worlds_per_condition':worlds,
        'candidate_state_actions_per_world':8,'budgets_terminal_observations_per_candidate':[2*8,4*8,2*16,4*16],
        'evaluation_samples_per_candidate':eval_samples,
        'frozen_methods':['balanced_random','policy_disagreement'],
        'policy_disagreement':'heuristic allocation to arm with most DP action-map changes under +/-1.96 standard-error perturbation; tie-break by least sampled arm',
        'uct':'persistent UCT exploration=0.5; one simulation per budget unit; policy extracted from visited action-value means; unseen states default LEFT',
        'matching':'same per-candidate count B of noisy terminal-arm observations for frozen training and UCT simulations; held-out evaluation uses disjoint RNG streams',
        'limitations':'same observation count is not identical computational cost; UCT transition/tree bookkeeping exceeds direct arm sampling; finite sample and policy extraction fallback remain diagnostic'},
      'summary':summaries,'rows':rows}
    target=Path(__file__).resolve().parents[1]/'results'/'dev'/'budget_matched_policy_uct_v6_31.json'
    target.write_text(json.dumps(out,indent=2)+'\n')
    for s in summaries: print(s)

if __name__=='__main__': main()
