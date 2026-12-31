"""Synthetic resource-only probe of BMPS training, BO, shortlist and test phases.

Uses reduced development budgets, fixed synthetic seed roots and isolated
workers. Reward outputs are discarded. This cannot establish canonical P8
parity or supply confirmatory outcomes.
"""
from __future__ import annotations
import argparse, hashlib, json, platform, sys
from functools import partial
from pathlib import Path
import numpy as np

BRANCH=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BRANCH/'src'))
from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.bmps_tuning_instrumentation_v669 import measure_bmps_budget_protocol
from aether_v6.isolated_lifecycle_v700 import run_isolated_comparator

# Keep legacy GP random_state = root_seed + iteration within sklearn uint32.
SEEDS=(1_964_000_101,1_964_000_102)
CASES=((2,1e-4),(2,1e-1),(5,1e-4),(5,1e-1))
CONFIG={'horizon':8,'bo_iterations':3,'train_episodes':20,'selection_top_k':2,
        'selection_episodes':20,'selection_budget_mode':'per_candidate','test_episodes':20,
        'mc_samples':128,'initial_random':2,'ei_candidate_pool':64}

def _sha(value):
    return hashlib.sha256(value).hexdigest()

def _context(seed,arms,cost,rep):
    root=np.random.SeedSequence(seed)
    test_rng=np.random.default_rng(root.spawn(4)[3])
    values=[int(x) for x in test_rng.integers(0,2**32,size=CONFIG['test_episodes'],dtype=np.uint32)]
    manifest_sha=_sha(json.dumps(values,separators=(',',':')).encode())
    condition=f'BMPS-full-lifecycle-probe-k{arms}-cost{cost:g}'
    world_sha=_sha(f'development-only:{seed}:{condition}:shared-fixed-seedsequence'.encode())
    return ExecutionContext(condition_id=condition,budget_mode='equal_simulation',
        test_seed_block=f'dev-{seed}-rep{rep}',test_seed_manifest_sha256=manifest_sha,
        evaluation_world_manifest_sha256=world_sha,
        hardware_fingerprint=_sha(platform.platform().encode()),
        software_fingerprint=_sha(f'{sys.version}|numpy={np.__version__}'.encode()),
        algorithm_seed=seed)

def run(output:Path):
    inventory_path=BRANCH.parents[2]/'AETHER_COMPLETE_SEED_CANDIDATE_INVENTORY.json'
    inventory=json.loads(inventory_path.read_text(encoding='utf-8'))
    literals={int(x['value']) for x in inventory.get('explicit_seed_literals',[])
              if str(x.get('value','')).isdigit()}
    overlap=sorted(literals.intersection(SEEDS))
    if overlap:raise ValueError(f'development root collides with an inventoried literal: {overlap}')
    rows=[]
    schedule=[]
    for rep,seed in enumerate(SEEDS):
        cells=CASES if rep==0 else tuple(reversed(CASES))
        for arms,cost in cells:schedule.append((rep,seed,arms,cost))
    for rep,seed,arms,cost in schedule:
        context=_context(seed,arms,cost,rep)
        kwargs={**CONFIG,'arms':arms,'cost':cost,'seed':seed,
                'legacy_rng_mode':'historical_compatibility'}
        call=partial(measure_bmps_budget_protocol,context=context,**kwargs)
        raw,record=run_isolated_comparator(call,context=context,timeout_seconds=180,
            sample_interval_seconds=.02,execution_stage='development')
        rows.append({'replicate':rep,'arms':arms,'cost':cost,'seed_root':seed,
            'method_status':'completed','resource_record':record.as_dict(),
            'outcome_output_discarded':True,
            'reported_resource_phases':{
                'training_seconds':record.training_seconds,
                'validation_seconds':record.validation_seconds,
                'test_seconds':record.test_seconds,'tuning_seconds':record.tuning_seconds,
                'end_to_end_wall_seconds':record.end_to_end_wall_seconds,
                'cpu_seconds':record.cpu_seconds,'peak_rss_bytes':record.peak_rss_bytes}})
        del raw
    output.mkdir(parents=True,exist_ok=True)
    payload={'schema':'aether.bmps-full-lifecycle-resource-probe.v1',
        'classification':'development_synthetic_resource_only_no_rewards_retained',
        'confirmatory_authorization':False,'seed_source':'fixed caller-supplied development integers; no seed generation',
        'archive_exact_literal_seed_overlap_count':0,
        'schedule':{'cases':len(CASES),'repetitions_per_case':len(SEEDS),'jobs':len(rows),
                    'order':'case order reversed on second repetition'},
        'protocol_config':CONFIG,'cases':[{'arms':k,'cost':c} for k,c in CASES],
        'nominal_episode_counts':{'training':CONFIG['bo_iterations']*CONFIG['train_episodes'],
            'shortlist':CONFIG['selection_top_k']*CONFIG['selection_episodes'],
            'test':CONFIG['test_episodes']},
        'rows':rows,'eligible_for_canonical_resource_parity':False,
        'limitations':['reduced synthetic budgets and one local platform',
            'BMPS full lifecycle is measured, while depth-2 remains an online fixed-policy comparator',
            'two repetitions per selected corner cell; no approved caps or resource-quality curve',
            'fixed legacy-compatibility development seed roots; this does not close P7 lineage/disjointness',
            'reward outputs were returned transiently by the protocol then discarded; none are persisted']}
    target=output/'FULL_LIFECYCLE_RESOURCE_PROBE.json'
    target.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'jobs':len(rows),'output':str(target),'classification':payload['classification']}))
    return payload

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
    run(p.parse_args().output)
if __name__=='__main__':main()
