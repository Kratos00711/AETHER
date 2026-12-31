from __future__ import annotations
import hashlib, json, random, secrets, statistics, sys
import numpy as np
from pathlib import Path
ROOT=Path('/mnt/data/AETHER_TrackB_Redesign_v4_audited/AETHER_TrackB_Redesign_v4')
OUT=Path('/mnt/data/AETHER_TrackB_Redesign_v4_execution')
sys.path.insert(0,str(ROOT/'src'))
from aether_v4.allocator import (AllocationRoot, normalized_return, dynamic_completed,
    equal_split_completed, fixed_prior_completed)
from aether_v4.model import (diagnostic_bias, posterior_high, incremental_terminal_value,
    exact_reference_values)
N=2000; BOOT=10000


def collect_seeds(obj, out):
    if isinstance(obj,dict):
        for k,v in obj.items():
            kl=str(k).lower()
            if kl in {'seed','seed_value','root_seed'}:
                try: out.add(int(v))
                except Exception: pass
            elif kl in {'seeds','root_seeds'} and isinstance(v,list):
                for x in v:
                    try: out.add(int(x))
                    except Exception: pass
            collect_seeds(v,out)
    elif isinstance(obj,list):
        for x in obj: collect_seeds(x,out)


def historical_sets():
    hist=set()
    for p in Path('/mnt/data/TrackB').rglob('*.json'):
        try: collect_seeds(json.loads(p.read_text()),hist)
        except Exception: pass
    dev=json.loads((ROOT/'configs'/'development_seed_manifest_v4.json').read_text())
    conf=json.loads((ROOT/'configs'/'confirmatory_seed_manifest_v4.json').read_text())
    for group in dev['roots'].values():
        for r in group: hist.add(int(r['seed']))
    for group in conf['roots'].values():
        for r in group: hist.add(int(r['seed']))
    return hist


def generate_seed_families():
    hist=historical_sets(); families={}; all_used=set()
    scenarios={
      'screen_sensitivity': [f'sens_{x:.2f}' for x in (.60,.75,.90,.95,.99)],
      'signal_weight': [f'w_{x:.2f}' for x in (0,.25,.5,.75,1)],
      'compute_cost': [f'cost_{x:.2f}' for x in (.01,.03,.06,.10,.15)],
    }
    for family,labels in scenarios.items():
        families[family]={}
        for label in labels:
            seeds=[]
            while len(seeds)<N:
                s=secrets.randbits(63)
                if s not in hist and s not in all_used:
                    seeds.append(s); all_used.add(s)
            families[family][label]=seeds
    return families, len(hist)


def root_with_sensitivity(seed, sensitivity):
    rng=random.Random(seed); n=4
    qualities=tuple(rng.random()<.5 for _ in range(n))
    signals=tuple(rng.random() < (sensitivity if qualities[i] else 1-sensitivity) for i in range(n))
    return AllocationRoot(qualities,signals,tuple([1.0,1.1,.9,1.2]))


def bootstrap(values, seed, reps=BOOT):
    arr=np.asarray(values,dtype=float); n=len(arr)
    rng=np.random.default_rng(seed)
    # Vectorized percentile bootstrap; only one scenario's index matrix is held in memory.
    idx=rng.integers(0,n,size=(reps,n),endpoint=False)
    draws=np.mean(arr[idx],axis=1)
    return {'mean':float(np.mean(arr)),'ci95_lower':float(np.quantile(draws,.025)),
            'ci95_upper':float(np.quantile(draws,.975)),'paired_sd':float(np.std(arr,ddof=1)),'n':n}


def compare_alloc(roots, a_fn, b_fn):
    ds=[]
    for r in roots:
        ds.append(normalized_return(r,a_fn(r))-normalized_return(r,b_fn(r)))
    return ds


def balanced_pair_aware(root, omitted):
    return tuple(i for i in range(len(root.qualities_high)) if i!=omitted)


def main():
    seed_path=OUT/'results'/'exploratory_seed_manifest_v1.json'
    if seed_path.exists():
        seed_doc_existing=json.loads(seed_path.read_text())
        families=seed_doc_existing['scenarios']
        n_hist=seed_doc_existing['historical_and_v4_unique_seed_values_screened']
    else:
        families, n_hist=generate_seed_families()
    seed_rows=[]
    for fam, groups in families.items():
        for label,seeds in groups.items():
            for i,s in enumerate(seeds): seed_rows.append({'family':fam,'scenario':label,'root':i+1,'seed':s})
    seed_doc={'classification':'post_confirmatory_exploratory_seed_manifest','created_after_confirmatory_execution':True,
              'n_unique_roots':len(seed_rows),'historical_and_v4_unique_seed_values_screened':n_hist,
              'unique_seed_values':len({r['seed'] for r in seed_rows}),
              'overlap_with_historical_and_v4_seed_values':0,'scenarios':families}
    if not seed_path.exists():
        seed_path.write_text(json.dumps(seed_doc,indent=2,sort_keys=True)+'\n')

    results={'classification':'exploratory_robustness_only','N_per_scenario':N,'seed_manifest_sha256':hashlib.sha256(seed_path.read_bytes()).hexdigest(),
             'historical_and_v4_unique_seed_values_screened':n_hist,'seed_roots':len(seed_rows),'seed_overlap':0}
    # A. Allocator baseline robustness and screen-sensitivity sweep.
    sens_rows={}
    for j,sens in enumerate((.60,.75,.90,.95,.99)):
        roots=[root_with_sensitivity(seed,sens) for seed in families['screen_sensitivity'][f'sens_{sens:.2f}']]
        dyn=lambda r: dynamic_completed(r.public_view(),10,signal_weight=.5)
        eq=lambda r: equal_split_completed(4,10)
        fp=lambda r: fixed_prior_completed(r.public_view(),10)
        bal=lambda r: balanced_pair_aware(r, (hash((sens,j)) + int(r.qualities_high[0]))%4) # replaced below by seed-index rotation
        # Pair-aware baseline rotates omitted project uniformly across roots, independent of observed signal/quality.
        balanced_d=[]; equal_d=[]; fixed_d=[]
        for i,r in enumerate(roots):
            dc=dyn(r)
            balanced=balanced_pair_aware(r,i%4)
            equal=eq(r)
            fixed=fp(r)
            balanced_d.append(normalized_return(r,dc)-normalized_return(r,balanced))
            equal_d.append(normalized_return(r,dc)-normalized_return(r,equal))
            fixed_d.append(normalized_return(r,dc)-normalized_return(r,fixed))
        sens_rows[f'{sens:.2f}']={
          'dynamic_minus_round_robin_equal':bootstrap(equal_d,1001+j),
          'dynamic_minus_fixed_prior':bootstrap(fixed_d,1101+j),
          'dynamic_minus_pair_aware_balanced':bootstrap(balanced_d,1201+j),
          'dynamic_mean_return':statistics.mean(normalized_return(r,dyn(r)) for r in roots),
          'equal_split_mean_return':statistics.mean(normalized_return(r,eq(r)) for r in roots),
          'fixed_prior_mean_return':statistics.mean(normalized_return(r,fp(r)) for r in roots),
          'pair_aware_mean_return':statistics.mean(normalized_return(r,balanced_pair_aware(r,i%4)) for i,r in enumerate(roots)),
          'dynamic_policy_assumed_screen_sensitivity':.95,
          'true_screen_sensitivity':sens}
    results['allocator_screen_sensitivity']=sens_rows

    # B. w ablation with same environment and one independent root family per w.
    weight_rows={}
    for j,w in enumerate((0,.25,.5,.75,1)):
        seeds=families['signal_weight'][f'w_{w:.2f}']
        roots=[root_with_sensitivity(seed,.95) for seed in seeds]
        returns=[normalized_return(r,dynamic_completed(r.public_view(),10,signal_weight=w)) for r in roots]
        weight_rows[f'{w:.2f}']={'mean_return':statistics.mean(returns),'sd_return':statistics.stdev(returns),
                                 'ci95_mean':bootstrap(returns,2001+j),
                                 'mean_completed_projects':statistics.mean(len(dynamic_completed(r.public_view(),10,signal_weight=w)) for r in roots)}
    results['allocator_signal_weight_ablation']=weight_rows

    # C. Compute-price sensitivity for adaptive stopping vs the best fixed query count.
    cost_rows={}; reference=exact_reference_values(); full_prior=reference['value_full_plan']
    for j,cost in enumerate((.01,.03,.06,.10,.15)):
        seeds=families['compute_cost'][f'cost_{cost:.2f}']; diffs=[]; adaptive_queries=[]
        fixed_utils={q:(.5 if q==0 else (.5-q*cost if q<3 else full_prior-3*cost)) for q in (0,1,2,3)}
        best_q=max(fixed_utils,key=fixed_utils.get)
        for seed in seeds:
            rng=random.Random(seed); high=rng.random()<.5
            positive=rng.random() < (.95 if high else .05)
            p_h=posterior_high(positive)
            use=incremental_terminal_value(p_h)>2*cost
            aq=1+(2 if use else 0); adaptive_queries.append(aq)
            bias=diagnostic_bias(high); full_acc=.5+.5*bias*bias
            adaptive_net=(full_acc if use else .5)-aq*cost
            fixed_net=(full_acc-3*cost) if best_q==3 else (.5-best_q*cost if best_q else .5)
            diffs.append(adaptive_net-fixed_net)
        cost_rows[f'{cost:.2f}']={'best_fixed_budget_queries':best_q,'best_fixed_expected_net_utility':fixed_utils[best_q],
            'adaptive_mean_queries':statistics.mean(adaptive_queries),'adaptive_minus_best_fixed':bootstrap(diffs,3001+j),
            'adaptive_policy_rule':'screen then complete both diagnostics iff posterior expected gain exceeds 2 × query cost'}
    results['stopping_compute_cost_sensitivity']=cost_rows
    out=OUT/'results'/'exploratory_robustness_v1.json'
    out.write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
    print(json.dumps(results,indent=2))

if __name__=='__main__': main()
