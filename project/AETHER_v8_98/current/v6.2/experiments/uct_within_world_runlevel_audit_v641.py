"""v6.41: run-level regret/disagreement association with world fixed effects.

Deterministic reanalysis of v6.40 policy maps and candidate records. No new UCT
searches, no tuning, and no confirmatory inference.
"""
from __future__ import annotations
import itertools, json
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import kendalltau, rankdata

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/dev/uct_policy_visitation_instrumentation_v6_40.json"
OUTPUT = ROOT / "results/dev/uct_within_world_runlevel_audit_v6_41.json"
BOOTSTRAPS = 5000
RNG_SEED = 6412026
EXPECTED_REPLICATES = 8
EXPECTED_LEAVES = 4


def _corr(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 3 or np.std(x) <= 1e-14 or np.std(y) <= 1e-14:
        return None
    return float(np.corrcoef(x, y)[0, 1])


def _within_world_center(records, field):
    groups = defaultdict(list)
    for r in records:
        groups[r['world_index']].append(r[field])
    means = {w: float(np.mean(v)) for w, v in groups.items()}
    return np.asarray([r[field] - means[r['world_index']] for r in records], float)


def _cluster_bootstrap_corr(world_records, n_boot=BOOTSTRAPS, seed=RNG_SEED):
    """Resample independent worlds; retain all 8 within-world run records."""
    rng = np.random.default_rng(seed)
    worlds = sorted(world_records)
    vals = []
    for _ in range(n_boot):
        chosen = rng.choice(worlds, size=len(worlds), replace=True)
        xx, yy = [], []
        for w in chosen:
            rows = world_records[int(w)]
            xx.extend([r['regret_centered'] for r in rows])
            yy.extend([r['disagreement_centered'] for r in rows])
        z = _corr(xx, yy)
        if z is not None:
            vals.append(z)
    if not vals:
        return {'interval_95': None, 'valid_draws': 0, 'requested_draws': n_boot}
    return {'interval_95': [float(np.quantile(vals, .025)), float(np.quantile(vals, .975))],
            'valid_draws': len(vals), 'requested_draws': n_boot}


def build_run_metrics(candidate_records, policy_map_records):
    cand = defaultdict(list)
    maps = defaultdict(dict)
    for r in candidate_records:
        k = (r['depth'], r['reward_model'], int(r['world_index']), float(r['exploration']), int(r['replicate']))
        cand[k].append(r)
    for r in policy_map_records:
        k = (r['depth'], r['reward_model'], int(r['world_index']), float(r['exploration']), tuple(r['leaf_key']))
        maps[k][int(r['replicate'])] = r
    out=[]
    for k, cr in cand.items():
        d, model, world, c, rep = k
        if len(cr) != EXPECTED_LEAVES:
            raise ValueError(f'Expected {EXPECTED_LEAVES} candidate records for {k}, got {len(cr)}')
        cr_by_leaf={tuple(x['leaf_key']):x for x in cr}
        leaf_scores=[]; leaf_common=[]; leaf_full=[]
        for leaf, this_cand in cr_by_leaf.items():
            group_key=(d,model,world,c,leaf)
            peer_maps=maps.get(group_key,{})
            if set(peer_maps) != set(range(EXPECTED_REPLICATES)):
                raise ValueError(f'Missing replicate policy maps for {group_key}')
            mine=peer_maps[rep]
            my_policy=mine['policy']; my_visited=set(mine['visited_state_keys'])
            peer_scores=[]; peer_common=[]; peer_full=[]
            for peer in range(EXPECTED_REPLICATES):
                if peer==rep: continue
                other=peer_maps[peer]; op=other['policy']; ov=set(other['visited_state_keys'])
                common=sorted(my_visited & ov)
                represented=sorted(set(my_policy) & set(op))
                if common:
                    peer_common.append(sum(my_policy[s] != op[s] for s in common)/len(common))
                if represented:
                    peer_full.append(sum(my_policy[s] != op[s] for s in represented)/len(represented))
            if peer_common: leaf_scores.append(float(np.mean(peer_common)))
            if peer_common: leaf_common.append(float(np.mean(peer_common)))
            if peer_full: leaf_full.append(float(np.mean(peer_full)))
        out.append({'depth':d,'reward_model':model,'world_index':world,'exploration':c,'replicate':rep,
                    'mean_four_candidate_regret':float(np.mean([x['policy_regret'] for x in cr])),
                    'mean_leave_one_run_out_common_visited_disagreement':float(np.mean(leaf_scores)) if leaf_scores else None,
                    'mean_leave_one_run_out_full_map_disagreement':float(np.mean(leaf_full)) if leaf_full else None,
                    'candidate_leaves_with_common_visited_comparison':len(leaf_scores)})
    return out


def analyze_condition(records, seed):
    # Fixed effects: demean regret and disagreement within each independent world.
    worlds=defaultdict(list)
    for r in records: worlds[r['world_index']].append(r)
    for w, rows in worlds.items():
        mr=float(np.mean([r['mean_four_candidate_regret'] for r in rows]))
        md=float(np.mean([r['mean_leave_one_run_out_common_visited_disagreement'] for r in rows]))
        for r in rows:
            r['regret_centered']=r['mean_four_candidate_regret']-mr
            r['disagreement_centered']=r['mean_leave_one_run_out_common_visited_disagreement']-md
    x=np.asarray([r['regret_centered'] for r in records]); y=np.asarray([r['disagreement_centered'] for r in records])
    pearson=_corr(y,x)
    # Within-world Spearman: rank within each world, then remove world mean ranks.
    sx=[]; sy=[]; world_tau=[]
    for rows in worlds.values():
        rx=rankdata([r['mean_four_candidate_regret'] for r in rows], method='average')
        ry=rankdata([r['mean_leave_one_run_out_common_visited_disagreement'] for r in rows], method='average')
        sx.extend((rx-rx.mean()).tolist()); sy.extend((ry-ry.mean()).tolist())
        tau=kendalltau([r['mean_four_candidate_regret'] for r in rows],
                       [r['mean_leave_one_run_out_common_visited_disagreement'] for r in rows]).statistic
        if np.isfinite(tau): world_tau.append(float(tau))
    spearman_fe=_corr(sy,sx)
    boot=_cluster_bootstrap_corr(worlds, seed=seed)
    # Within-world OLS slope with world fixed effects; equivalent to centered slope.
    slope=float(np.dot(y,x)/np.dot(y,y)) if np.dot(y,y)>1e-15 else None
    # Summaries of per-world within-world association.
    world_corr=[_corr([r['mean_leave_one_run_out_common_visited_disagreement'] for r in rows],
                      [r['mean_four_candidate_regret'] for r in rows]) for rows in worlds.values()]
    world_corr=[z for z in world_corr if z is not None]
    return {'n_independent_worlds':len(worlds),'n_run_level_records':len(records),
            'n_runs_per_world':EXPECTED_REPLICATES,
            'fixed_effect_pearson_r':pearson,'world_cluster_bootstrap_95pct_interval':boot['interval_95'],
            'bootstrap_valid_draws':boot['valid_draws'],'bootstrap_requested_draws':boot['requested_draws'],
            'fixed_effect_spearman_r':spearman_fe,
            'mean_within_world_kendall_tau_b':float(np.mean(world_tau)) if world_tau else None,
            'median_within_world_pearson_r':float(np.median(world_corr)) if world_corr else None,
            'fraction_worlds_positive_within_world_r':float(np.mean(np.asarray(world_corr)>0)) if world_corr else None,
            'fixed_effect_slope_regret_per_unit_disagreement':slope,
            'mean_run_regret':float(np.mean([r['mean_four_candidate_regret'] for r in records])),
            'mean_run_disagreement':float(np.mean([r['mean_leave_one_run_out_common_visited_disagreement'] for r in records])),
            'interpretation':'within-world run-level association after removing world means; observational, exploratory, non-causal'}


def main():
    data=json.loads(SOURCE.read_text())
    run_metrics=build_run_metrics(data['candidate_records'],data['policy_map_records'])
    cond=defaultdict(list)
    for r in run_metrics: cond[(r['depth'],r['reward_model'],r['exploration'])].append(r)
    results=[]
    for (d,m,c), rows in sorted(cond.items()):
        seed=RNG_SEED+d*100000+(['correlated_gaussian','uncorrelated_uniform'].index(m))*10000+int(round(c*100))
        results.append({'depth':d,'reward_model':m,'exploration':c,**analyze_condition(rows,seed)})
    out={'experiment':'uct_within_world_runlevel_audit_v6_41',
         'classification':'deterministic reanalysis of v6.40 replay; not new independent replication; not confirmatory',
         'source':'uct_policy_visitation_instrumentation_v6_40.json',
         'design':{'independent_worlds_per_condition':48,'independent_search_runs_per_world':8,
                   'candidate_leaves_per_run':4,'exploration_grid_frozen':[0.5,float(np.sqrt(2)),2.0],
                   'run_disagreement':'For each run and each candidate leaf, average policy mismatch against the other seven runs over states visited by both; average across four candidate leaves.',
                   'world_control':'Within each world, subtract the world mean from run-level regret and disagreement; fixed-effect association is computed on centered observations.',
                   'uncertainty':'5,000 nonparametric cluster-bootstrap draws resampling independent worlds and retaining all eight run records within each sampled world.',
                   'limitations':'same deterministic worlds/search runs as v6.40; not independent replication; eight runs/world yields noisy within-world association; metrics share policy maps and are observational; no causal interpretation; no multiplicity adjustment'},
         'condition_results':results,'run_level_records':run_metrics}
    OUTPUT.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'condition_results':results,'run_level_records':len(run_metrics),'output_bytes':OUTPUT.stat().st_size},indent=2))
if __name__=='__main__': main()
