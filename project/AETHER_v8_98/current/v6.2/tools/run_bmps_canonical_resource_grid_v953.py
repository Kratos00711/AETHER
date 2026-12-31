"""Outcome-blind resource profile at declared canonical BMPS budgets.

Development-only. Runs all 28 arm/cost cells once with the local protocol
budgets and discards all reward outputs. Fixed caller-supplied development
roots are screened against inventoried literals and prior dev manifests.
One observation per cell is not an approved cap or adequate repeat profile.
"""
from __future__ import annotations
import argparse,hashlib,json,platform,sys,time
from functools import partial
from pathlib import Path
import numpy as np

BRANCH=Path(__file__).resolve().parents[1]; WORKSPACE=BRANCH.parents[2]
sys.path.insert(0,str(BRANCH/'src'))
from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.bmps_tuning_instrumentation_v669 import measure_bmps_budget_protocol
from aether_v6.isolated_lifecycle_v700 import run_isolated_comparator

ARMS=(2,3,4,5)
COSTS=(1e-4,10**(-3.5),1e-3,10**(-2.5),1e-2,10**(-1.5),1e-1)
CONFIG={'horizon':25,'bo_iterations':10,'train_episodes':1000,
        'selection_top_k':5,'selection_episodes':5000,
        'selection_budget_mode':'per_candidate','test_episodes':2000,
        'mc_samples':3000,'initial_random':3,'ei_candidate_pool':512}
BASE=1_970_000_000

def sha(b):return hashlib.sha256(b).hexdigest()

def context_for(seed,k,cost,protocol_hash):
    root=np.random.SeedSequence(seed);rng=np.random.default_rng(root.spawn(4)[3])
    test=[int(v) for v in rng.integers(0,2**32,size=CONFIG['test_episodes'],dtype=np.uint32)]
    th=sha(json.dumps(test,separators=(',',':')).encode())
    cond=f'BMPS-canonical-resource-k{k}-cost{cost:.10g}'
    return ExecutionContext(condition_id=cond,budget_mode='equal_simulation',
      test_seed_block=f'development-root-{seed}',test_seed_manifest_sha256=th,
      evaluation_world_manifest_sha256=sha(f'{protocol_hash}:{seed}:{cond}'.encode()),
      hardware_fingerprint=sha(platform.platform().encode()),
      software_fingerprint=sha(f'{sys.version}|numpy={np.__version__}'.encode()),
      algorithm_seed=seed)

def collect_used_roots():
    used=set()
    inventory=WORKSPACE/'AETHER_COMPLETE_SEED_CANDIDATE_INVENTORY.json'
    inv=json.loads(inventory.read_text(encoding='utf-8'))
    used.update(int(x['value']) for x in inv.get('explicit_seed_literals',[]) if str(x.get('value','')).isdigit())
    for p in (BRANCH/'publication/development_pilots').rglob('DEVELOPMENT_ONLY_MANIFEST.json'):
        try:d=json.loads(p.read_text(encoding='utf-8'))
        except Exception:continue
        for root in d.get('roots',[]):
            if isinstance(root.get('seed'),int):used.add(root['seed'])
    return used,sha(inventory.read_bytes())

def run(out:Path, *, timeout=7200):
    out.mkdir(parents=True,exist_ok=True)
    prior=out/'CANONICAL_RESOURCE_GRID_RESULT.json'
    if prior.exists():raise FileExistsError(f'refusing to overwrite prior run: {prior}')
    protocol_path=BRANCH/'publication/v9_28_stage2_protocol/AETHER_v9_28_STAGE2_COMPARISON_PROTOCOL.md'
    protocol_hash=sha(protocol_path.read_bytes());used,inventory_hash=collect_used_roots()
    cells=[(k,c) for k in ARMS for c in COSTS]
    seeds=[BASE+i for i in range(len(cells))]
    overlap=sorted(set(seeds)&used)
    if overlap:raise RuntimeError(f'development root overlaps known explicit root/literal: {overlap}')
    schedule={'schema':'aether.bmps-canonical-resource-dev-schedule.v953',
      'classification':'development_only_resource_measurement_no_rewards',
      'confirmatory_authorization':False,'protocol_sha256':protocol_hash,
      'inventory_sha256':inventory_hash,'seed_policy':'fixed deterministic development roots; no seed generation',
      'exact_literal_or_known_root_overlap_count':0,'arms':list(ARMS),'costs':list(COSTS),
      'config':CONFIG,'cells':[{'arms':k,'cost':c,'development_seed_root':s} for (k,c),s in zip(cells,seeds)],
      'planned_cell_count':len(cells),'completed_cells':0}
    schedule_path=out/'DEVELOPMENT_ONLY_SCHEDULE.json';schedule_path.write_text(json.dumps(schedule,indent=2)+'\n',encoding='utf-8')
    rows=[]
    for ci,((k,cost),seed) in enumerate(zip(cells,seeds)):
        ctx=context_for(seed,k,cost,protocol_hash)
        args={**CONFIG,'arms':k,'cost':cost,'seed':seed,'legacy_rng_mode':'historical_compatibility'}
        start=time.time()
        try:
            raw,record=run_isolated_comparator(
                partial(measure_bmps_budget_protocol,context=ctx,**args),context=ctx,
                timeout_seconds=timeout,sample_interval_seconds=.05,
                execution_stage='development')
            row={'arms':k,'cost':cost,'status':'completed','seed_root':seed,
                 'elapsed_utc_seconds':time.time()-start,'resource_record':record.as_dict(),
                 'reward_output_discarded':True}
            del raw
        except TimeoutError as exc:
            row={'arms':k,'cost':cost,'status':'timeout','seed_root':seed,
                 'elapsed_utc_seconds':time.time()-start,'error_type':type(exc).__name__,
                 'error':str(exc),'resource_record':None,'reward_output_discarded':True}
        except Exception as exc:
            row={'arms':k,'cost':cost,'status':'failed','seed_root':seed,
                 'elapsed_utc_seconds':time.time()-start,'error_type':type(exc).__name__,
                 'error':str(exc),'resource_record':None,'reward_output_discarded':True}
        rows.append(row);schedule['completed_cells']=len(rows)
        (out/'PROGRESS.json').write_text(json.dumps({'completed_cells':len(rows),'planned_cells':len(cells),'last_cell':row},indent=2)+'\n',encoding='utf-8')
        # Preserve atomic partial data after every cell.
        partial_path=out/'PARTIAL_RESOURCE_RECORDS.json'
        partial_tmp=partial_path.with_suffix('.tmp')
        partial_tmp.write_text(json.dumps({'schedule':schedule,'rows':rows},indent=2,allow_nan=False)+'\n',encoding='utf-8')
        partial_tmp.replace(partial_path)
        print(json.dumps({'completed':len(rows),'planned':len(cells),'cell':[k,cost],'status':row['status'],'elapsed_s':round(row['elapsed_utc_seconds'],2)}),flush=True)
    final={'schema':'aether.bmps-canonical-budget-resource-grid.v953',
      'classification':'development_only_resource_measurement_no_rewards_or_quality_analysis',
      'confirmatory_authorization':False,'protocol_sha256':protocol_hash,
      'inventory_sha256':inventory_hash,'known_root_overlap_count':0,
      'hardware_fingerprint':sha(platform.platform().encode()),
      'software_fingerprint':sha(f'{sys.version}|numpy={np.__version__}'.encode()),
      'schedule':schedule,'rows':rows,'outcomes_saved_or_compared':False,
      'eligible_for_canonical_resource_parity':False,
      'limitations':['one run per cell; no repeat-based cap uncertainty','only BMPS full lifecycle measured; no matched depth2 resource-quality panel',
        'fixed roots are development-only and exact inventory matching does not prove transformed historical disjointness',
        'no study caps were set from this profile','worker failure/timeout preserved; no result is imputed']}
    final_path=out/'CANONICAL_RESOURCE_GRID_RESULT.json';tmp=final_path.with_suffix('.tmp')
    tmp.write_text(json.dumps(final,indent=2,allow_nan=False)+'\n',encoding='utf-8');tmp.replace(final_path)
    print(json.dumps({'result':str(final_path),'completed':sum(r['status']=='completed' for r in rows),'failed':sum(r['status']=='failed' for r in rows),'timeouts':sum(r['status']=='timeout' for r in rows)}),flush=True)
    return final

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--timeout-seconds',type=int,default=7200);a=p.parse_args();run(a.output,timeout=a.timeout_seconds)
if __name__=='__main__':main()
