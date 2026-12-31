"""Development-only full-grid BMPS/depth-2 isolated resource pilot; no outcomes saved."""
from __future__ import annotations
import hashlib,json,platform,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from aether_v6.bmps import bmps_multi_action
from aether_v6.bmps_bounded_lookahead_v926 import choose_bounded_lookahead_action
from aether_v6.baseline_instrumentation_v668 import ExecutionContext,_record
from aether_v6.bmps_resource_accounting_v664 import ResourceCaps
from aether_v6.development_rng_manifest_v945 import DevelopmentManifestBoundRNGServiceV945,canonical_development_manifest_sha256
from aether_v6.isolated_lifecycle_v700 import run_isolated_comparator
from aether_v6.resource_parity_panel_v945 import run_resource_parity_panel_v945
from aether_v6.rng_handoff_registry_v944 import SQLiteUInt32HandoffRegistry
from run_bmps_resource_parity_pilot_v950 import _DevBindings,_method_call,_software_fingerprint

ARMS=(2,3,4,5); COSTS=(1e-4,10**(-3.5),1e-3,10**(-2.5),1e-2,10**(-1.5),1e-1)
HORIZON=25; MC=512; REPS=8; SEED_BASE=9_630_000_000

def run(out:Path):
 prior=json.loads((ROOT/'publication/development_pilots/v949_bmps_fullgrid_variance/DEVELOPMENT_ONLY_MANIFEST.json').read_text())
 protocol_hash=prior['protocol_sha256']; roots=[]; conditions=[]
 for k in ARMS:
  for ci,cost in enumerate(COSTS):
   condition=f'BMPS-depth2-resource-k{k}-h25-cost{cost:.10g}'
   conditions.append((k,cost,condition))
   for rep in range(REPS):
    key=f'k{k}-c{ci}-r{rep}'
    base=SEED_BASE+len(conditions[:-1])*REPS*3+rep*3
    roots.extend([{'root_id':f'{key}-env','rng_role':'environment','seed':base},
                  {'root_id':f'{key}-pot','rng_role':'potential_outcomes','seed':base+1},
                  {'root_id':f'{key}-policy','rng_role':'policy','seed':base+2}])
 manifest={'schema':'aether.synthetic-development-rng-manifest.v1','classification':'development_synthetic_only','execution_stage':'development','manifest_id':'aether-v951-bmps-depth2-resource-grid-r8','protocol_sha256':protocol_hash,'confirmatory_authorization':False,'seed_source':'caller_supplied_fixed_synthetic_values','roots':roots}
 inventory_path=ROOT.parents[2]/'AETHER_COMPLETE_SEED_CANDIDATE_INVENTORY.json'
 inventory=json.loads(inventory_path.read_text()); literals={int(x['value']) for x in inventory['explicit_seed_literals'] if str(x['value']).isdigit()}
 overlap=sorted(literals.intersection(x['seed'] for x in roots))
 if overlap: raise RuntimeError(f'archive literal overlap: {overlap[:8]}')
 mhash=canonical_development_manifest_sha256(manifest);out.mkdir(parents=True,exist_ok=True)
 (out/'DEVELOPMENT_ONLY_MANIFEST.json').write_text(json.dumps({**manifest,'manifest_sha256':mhash},indent=2)+'\n')
 regpath=out/'uint32_handoffs.sqlite'; service=DevelopmentManifestBoundRNGServiceV945.from_synthetic_manifest(manifest,expected_manifest_sha256=mhash,expected_protocol_sha256=protocol_hash)
 software=_software_fingerprint(); hardware=hashlib.sha256(platform.platform().encode()).hexdigest(); rows=[]
 for k,cost,condition in conditions:
  for rep in range(REPS):
   key=f'k{k}-c{COSTS.index(cost)}-r{rep}'
   er,el=service.issue(root_id=f'{key}-env',role='environment',purpose='shared-beta-world')
   pr,pl=service.issue(root_id=f'{key}-pot',role='potential_outcomes',purpose='shared-potential-outcomes')
   theta=er.beta(1.0,1.0,size=k); potential=pr.random((k,HORIZON-1))<theta[:,None]
   worldhash=hashlib.sha256(np.asarray(theta,dtype='<f8').tobytes()+potential.astype(np.uint8).tobytes()).hexdigest()
   whash=hashlib.sha256(f'{mhash}:{key}:{worldhash}'.encode()).hexdigest()
   common=dict(condition_id=condition,budget_mode='equal_wallclock',test_seed_block=key,test_seed_manifest_sha256=mhash,evaluation_world_manifest_sha256=whash,hardware_fingerprint=hardware,software_fingerprint=software,wallclock_measurement_method='spawn_worker_outer_perf_counter')
   contexts={m:ExecutionContext(**common,algorithm_seed=rep+(100 if m=='bmps' else 0)) for m in ('bmps','depth2')}
   calls={'bmps':lambda t=theta.copy(),p=potential.copy(),r=rep,c=contexts['bmps'],key=key: _method_call('bmps',theta=t,potential=p,manifest=manifest,manifest_hash=mhash,protocol_hash=protocol_hash,registry_path=str(regpath),policy_root_id=f'{key}-policy',context=c,arms=k,horizon=HORIZON,cost=cost,mc_samples=MC),
          'depth2':lambda t=theta.copy(),p=potential.copy(),c=contexts['depth2']: _method_call('depth2',theta=t,potential=p,manifest=manifest,manifest_hash=mhash,protocol_hash=protocol_hash,registry_path=str(regpath),policy_root_id='unused-depth2',context=c,arms=k,horizon=HORIZON,cost=cost,mc_samples=MC)}
   order=['bmps','depth2'] if rep%2==0 else ['depth2','bmps']
   panel=run_resource_parity_panel_v945(calls,contexts=contexts,expected_method_ids=order,required_fields=('test_episodes','end_to_end_wall_seconds','cpu_seconds','peak_rss_bytes'),caps=ResourceCaps(end_to_end_wall_seconds=120.0,cpu_seconds=120.0,peak_rss_bytes=2_000_000_000),timeout_seconds=120.0,sample_interval_seconds=.02)
   rows.append({'condition':condition,'arms':k,'cost':cost,'replicate':rep,'world_sha256':worldhash,'world_lineage':[el,pl],'order':order,'panel':panel})
   if len(rows)%16==0:
    (out/'PROGRESS.json').write_text(json.dumps({'completed_pairs':len(rows),'planned_pairs':len(conditions)*REPS},indent=2))
 result={'schema':'aether.bmps-depth2-resource-only-full-grid-development.v951','classification':'development_only_resource_measurement_no_rewards_or_performance_comparison','confirmatory_authorization':False,'protocol_parameters':{'arms':list(ARMS),'costs':list(COSTS),'horizon':HORIZON,'mc_samples':MC,'replicates_per_cell':REPS,'cells':len(conditions)},'outcomes_saved_or_compared':False,'manifest_sha256':mhash,'literal_seed_overlap_count':0,'order_balance':'4 bmps-first and 4 depth2-first runs per cell','rows':rows,'rng_registry_audit':SQLiteUInt32HandoffRegistry(regpath).audit_record(manifest_sha256=mhash),'eligible_for_canonical_resource_parity':False,'limitations':['one platform','resource-only; policy rewards deliberately not retained','fixed local BMPS feature weights; training/BO and shortlist lifecycle excluded','8 repetitions per cell are development estimates, not study caps','unlike native work counters are reported separately']}
 (out/'RESOURCE_GRID_RESULT.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
 (out/'PROGRESS.json').unlink(missing_ok=True)
 return result
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=run(a.output);print(json.dumps({'pairs':len(r['rows']),'conditions':r['protocol_parameters']['cells'],'manifest_sha256':r['manifest_sha256'],'handoffs':r['rng_registry_audit'].get('registered_handoffs')},indent=2))

