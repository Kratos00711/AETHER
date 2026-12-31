from __future__ import annotations
import hashlib,json,random,secrets,statistics,sys
from pathlib import Path
import numpy as np
ROOT=Path('/mnt/data/AETHER_TrackB_Redesign_v4_audited/AETHER_TrackB_Redesign_v4')
OUT=Path('/mnt/data/AETHER_TrackB_Redesign_v4_execution')
sys.path.insert(0,str(ROOT/'src'))
from aether_v4.allocator import AllocationRoot,normalized_return,dynamic_completed
from aether_v4.model import diagnostic_bias,posterior_high,incremental_terminal_value,exact_reference_values
N=2000; BOOT=10000


def collect(o,s):
    if isinstance(o,dict):
        for k,v in o.items():
            if str(k).lower() in {'seed','seed_value','root_seed'}:
                try:s.add(int(v))
                except:pass
            collect(v,s)
    elif isinstance(o,list):
        for x in o:collect(x,s)


def all_forbidden():
    s=set()
    for p in Path('/mnt/data/TrackB').rglob('*.json'):
        try:collect(json.loads(p.read_text()),s)
        except:pass
    for p in [ROOT/'configs'/'development_seed_manifest_v4.json',ROOT/'configs'/'confirmatory_seed_manifest_v4.json',OUT/'results'/'exploratory_seed_manifest_v1.json']:
        if p.exists():
            try:collect(json.loads(p.read_text()),s)
            except:pass
    return s


def boot(v,seed):
    a=np.asarray(v,dtype=float); n=len(a); rng=np.random.default_rng(seed)
    idx=rng.integers(0,n,size=(BOOT,n),endpoint=False); m=a[idx].mean(axis=1)
    return {'mean':float(a.mean()),'ci95_lower':float(np.quantile(m,.025)),
            'ci95_upper':float(np.quantile(m,.975)),'paired_sd':float(a.std(ddof=1)),'n':n}


def main():
    forbidden=all_forbidden(); seeds=[]
    while len(seeds)<N:
        x=secrets.randbits(63)
        if x not in forbidden and x not in seeds: seeds.append(x)
    seed_doc={'classification':'post_confirmatory_paired_exploratory_seed_manifest','created_after_v1_exploratory_results':True,
      'unique_roots':len(seeds),'overlap_with_historical_development_confirmatory_and_v1_exploratory':0,'seeds':seeds}
    sp=OUT/'results'/'exploratory_seed_manifest_v2.json'
    sp.write_text(json.dumps(seed_doc,indent=2,sort_keys=True)+'\n')

    roots=[]
    for seed in seeds:
        rng=random.Random(seed); high=rng.random()<.5
        positive=rng.random() < (.95 if high else .05)
        roots.append((seed,high,positive))
    stakes=(1.0,1.1,.9,1.2)
    weight_returns={}
    policies={}
    for w in (0,.25,.5,.75,1):
        vals=[]
        for seed,high,positive in roots:
            root=AllocationRoot((high,high,high,high),(positive,positive,positive,positive),stakes)
            chosen=dynamic_completed(root.public_view(),10,signal_weight=w)
            vals.append(normalized_return(root,chosen))
        weight_returns[w]=vals
    weight_results={}
    base=weight_returns[.5]
    for j,w in enumerate((0,.25,.5,.75,1)):
        weight_results[str(w)]={'mean_return':statistics.mean(weight_returns[w]),
          'ci95_mean':boot(weight_returns[w],4000+j),
          'difference_vs_frozen_w_0_5':boot([x-y for x,y in zip(weight_returns[w],base)],4100+j)}

    # Cost comparisons share the exact same latent quality and screen draw across prices.
    full_prior=exact_reference_values()['value_full_plan']; costs=(.01,.03,.06,.10,.15)
    cost_data={c:[] for c in costs}; query_data={c:[] for c in costs}; fixed_choice={}
    for c in costs:
        utilities={q:(.5 if q==0 else (.5-q*c if q<3 else full_prior-3*c)) for q in (0,1,2,3)}
        fixed_choice[c]=max(utilities,key=utilities.get)
    for seed,high,positive in roots:
        p_h=posterior_high(positive); bias=diagnostic_bias(high); full_acc=.5+.5*bias*bias
        for c in costs:
            use=incremental_terminal_value(p_h)>2*c
            aq=1+(2 if use else 0); adaptive=(full_acc if use else .5)-aq*c
            fq=fixed_choice[c]; fixed=(full_acc-3*c) if fq==3 else (.5-fq*c if fq else .5)
            cost_data[c].append(adaptive-fixed); query_data[c].append(aq)
    cost_results={}
    for j,c in enumerate(costs):
        cost_results[str(c)]={'best_fixed_budget_queries':fixed_choice[c],
          'adaptive_mean_queries':statistics.mean(query_data[c]),
          'adaptive_minus_best_fixed':boot(cost_data[c],4200+j),
          'paired_difference_vs_cost_0_03':boot([x-y for x,y in zip(cost_data[c],cost_data[.03])],4300+j)}
    result={'classification':'exploratory_paired_parameter_ablation','N':N,
      'seed_manifest_sha256':hashlib.sha256(sp.read_bytes()).hexdigest(),
      'weights':weight_results,'cost_sensitivity':cost_results,
      'note':'Same 2,000 roots are reused across settings within each paired parameter sweep; this is exploratory only.'}
    op=OUT/'results'/'exploratory_paired_ablation_v2.json'
    op.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
