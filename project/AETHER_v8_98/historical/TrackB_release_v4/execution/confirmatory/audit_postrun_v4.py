from __future__ import annotations
import hashlib,json,os,subprocess,sys
from pathlib import Path
PKG=Path('/mnt/data/AETHER_TrackB_Redesign_v4_audited/AETHER_TrackB_Redesign_v4')
OUT=Path('/mnt/data/AETHER_TrackB_Redesign_v4_execution')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((PKG/'configs'/'confirmatory_seed_manifest_v4.json').read_text())
ledger=json.loads((OUT/'seed_use_ledger_v4_execution.json').read_text())
expected={'G1':64,'G2':100,'G3':64,'G5_H2':64,'G5_H3_H4':64}
actual_rows={}; row_checks={}
for group,n in expected.items():
    payload=json.loads((OUT/'results'/f'{group}_checkpoint.json').read_text())
    rows=payload['rows']; actual_rows[group]=rows
    primary=[r for r in manifest['roots'][group] if r['role']=='primary']
    expected_ids={r['root_id'] for r in primary}
    got_ids={r['root_id'] for r in rows}
    expected_seeds={r['root_id']:int(r['seed']) for r in primary}
    row_checks[group]={'expected_rows':n,'actual_rows':len(rows),'root_ids_exact_match':got_ids==expected_ids,
       'seed_values_match_manifest':all(expected_seeds.get(r['root_id'])==r['seed'] for r in rows),
       'no_duplicate_root_ids':len(got_ids)==len(rows),'pass':len(rows)==n and got_ids==expected_ids and all(expected_seeds.get(r['root_id'])==r['seed'] for r in rows) and len(got_ids)==len(rows)}

consumed={rid:e for rid,e in ledger['entries'].items() if e.get('status')=='consumed'}
unused={rid:e for rid,e in ledger['entries'].items() if e.get('status')=='unused'}
retired={rid:e for rid,e in ledger['entries'].items() if e.get('status')=='retired'}
all_primary_ids={r['root_id'] for g in expected for r in manifest['roots'][g] if r['role']=='primary'}
expected_primary_total=sum(expected.values())
result_ids={r['root_id'] for rows in actual_rows.values() for r in rows}
checks={
 'all_registered_primary_roots_have_results':result_ids==all_primary_ids,
 'all_primary_roots_consumed':set(consumed)==all_primary_ids,
 'all_consumed_run_ids_match':all(e.get('run_id')=='AETHER_V4_CONFIRMATORY_2026-11-30' for e in consumed.values()),
 'all_reserves_unused':all(e.get('role')=='reserve' for e in unused.values()) and len(unused)==39,
 'no_retired_roots':len(retired)==0,
 'consumed_count_matches':ledger.get('consumed_count')==expected_primary_total==356,
 'manifest_hash_bound':ledger.get('manifest_sha256')==sha(PKG/'configs'/'confirmatory_seed_manifest_v4.json'),
 'frozen_seed_ledger_unchanged':sha(PKG/'configs'/'seed_use_ledger_v4.json')==json.loads((PKG/'prereg'/'freeze_integrity_v4.json').read_text())['files']['configs/seed_use_ledger_v4.json'],
 'confirmatory_groups_valid':all(x['pass'] for x in row_checks.values()),
}
# Re-run frozen-package integrity verification after experiment; the immutable package must remain unchanged.
proc=subprocess.run([sys.executable,str(PKG/'scripts'/'verify_freeze_v4.py')],
 env={**os.environ,'PYTHONPATH':str(PKG/'src')},capture_output=True,text=True)
checks['frozen_package_verification_still_passes']=proc.returncode==0
report={'classification':'post_confirmatory_integrity_audit','checks':checks,'group_checks':row_checks,
 'registered_roots':len(ledger['entries']),'consumed_primary_roots':len(consumed),'unused_reserves':len(unused),
 'retired_roots':len(retired),'raw_result_hashes':{g:sha(OUT/'results'/f'{g}_checkpoint.json') for g in expected},
 'execution_ledger_sha256':sha(OUT/'seed_use_ledger_v4_execution.json'),
 'frozen_integrity_verification_stdout':proc.stdout,'pass':all(checks.values())}
(OUT/'results'/'postrun_integrity_audit_v4.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps(report,indent=2))
if not report['pass']:raise SystemExit(1)
