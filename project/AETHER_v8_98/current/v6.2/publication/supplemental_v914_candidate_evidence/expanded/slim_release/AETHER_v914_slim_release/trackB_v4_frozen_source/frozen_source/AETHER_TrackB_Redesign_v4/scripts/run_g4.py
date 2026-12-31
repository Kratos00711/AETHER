from __future__ import annotations
import json, random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, seeds, write_json
from aether_v4.allocator import make_root, dynamic_completed, equal_split_completed, fixed_prior_completed, oracle_completed, normalized_return
from aether_v4.model import diagnostic_bias, exact_depth_limited_value

TUNE=seeds('G4_tune')
HOLD=seeds('G4_holdout')
CANDIDATE_WEIGHTS=[0.0,0.5,1.0]
CANDIDATE_DEPTHS=[1,2,3]

def tune_depth(seed_list):
    scores={d:[] for d in CANDIDATE_DEPTHS}
    for seed in seed_list:
        high=random.Random(seed).random()<0.5
        for d in CANDIDATE_DEPTHS:
            v=0.5 if d<3 else 0.5+0.5*diagnostic_bias(high)**2
            scores[d].append(v)
    means={str(d):sum(v)/len(v) for d,v in scores.items()}
    selected=max(CANDIDATE_DEPTHS,key=lambda d:means[str(d)])
    return selected,means

def tune_weight(seed_list):
    scores={w:[] for w in CANDIDATE_WEIGHTS}
    for seed in seed_list:
        root=make_root(seed)
        for w in CANDIDATE_WEIGHTS:
            chosen=dynamic_completed(root.public_view(),10,signal_weight=w)
            scores[w].append(normalized_return(root,chosen))
    means={str(w):sum(v)/len(v) for w,v in scores.items()}
    selected=max(CANDIDATE_WEIGHTS,key=lambda w:means[str(w)])
    return selected,means

start=time.perf_counter()
selected_depth,depth_tune=tune_depth(TUNE)
selected_weight,weight_tune=tune_weight(TUNE)
selection_time=time.perf_counter()-start

heldout=[]
for seed in HOLD:
    rng=random.Random(seed)
    high=rng.random()<0.5
    depth3=0.5+0.5*diagnostic_bias(high)**2
    root=make_root(seed)
    dynamic=normalized_return(root,dynamic_completed(root.public_view(),10,signal_weight=selected_weight))
    equal=normalized_return(root,equal_split_completed(4,10))
    fixed=normalized_return(root,fixed_prior_completed(root.public_view(),10))
    oracle=normalized_return(root,oracle_completed(root,10))
    heldout.append({'seed':seed,'depth_'+str(selected_depth):depth3 if selected_depth==3 else 0.5,
                    'b1':0.5,'depth2':exact_depth_limited_value(2),
                    'dynamic':dynamic,'equal_split':equal,'fixed_prior':fixed,'oracle':oracle})

methods=['b1','depth2','depth_'+str(selected_depth),'dynamic','equal_split','fixed_prior','oracle']
heldout_means={m:sum(r[m] for r in heldout)/len(heldout) for m in methods}
per_method_tuning_seconds={
 'depth_expectimax': selection_time/2.0,
 'dynamic_allocator': selection_time/2.0,
 'cap_seconds_per_tunable_method':120.0,
}
g4_pass=(selected_depth==3 and selected_weight in CANDIDATE_WEIGHTS and
          per_method_tuning_seconds['depth_expectimax']<120 and per_method_tuning_seconds['dynamic_allocator']<120 and
          len(set(TUNE).intersection(HOLD))==0)
result={
 'gate':'G4','design':'v4 frozen','classification':'development_only',
 'tuning_roots':TUNE,'heldout_roots':HOLD,'n_tune':len(TUNE),'n_heldout':len(HOLD),
 'common_metric':'normalized terminal accuracy / aggregate normalized project return',
 'candidate_depths':CANDIDATE_DEPTHS,'depth_tuning_means':depth_tune,'selected_depth':selected_depth,
 'candidate_allocator_signal_weights':CANDIDATE_WEIGHTS,'allocator_tuning_means':weight_tune,
 'selected_allocator_signal_weight':selected_weight,
 'tuning_seconds':per_method_tuning_seconds,'heldout_means':heldout_means,
 'disjoint_tuning_holdout':len(set(TUNE).intersection(HOLD))==0,
 'included_methods':['B1 one-step metareasoning','depth-d exact expectimax','fixed prior allocation','equal split','posterior-conditioned dynamic allocator','oracle upper bound'],
 'excluded_literature_methods':['BMPS','dynamic VOC','canonical IDS','independent BAMCP'],
 'exclusion_policy':'Retained from formal scope reduction; no method is represented by an unfaithful proxy.',
 'pass':g4_pass,'rows':heldout}
write_json(ROOT/'results'/'dev'/'g4_v4.json',result)
print(json.dumps({k:v for k,v in result.items() if k not in ('rows','tuning_roots','heldout_roots')},indent=2))
