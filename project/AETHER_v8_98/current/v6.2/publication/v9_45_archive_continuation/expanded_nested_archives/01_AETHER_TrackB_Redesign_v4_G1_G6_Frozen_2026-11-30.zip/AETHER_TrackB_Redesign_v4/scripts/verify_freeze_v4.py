from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT
from aether_v4.seed_ledger import SeedLedger

MANIFEST_REL='prereg/freeze_integrity_v4.json'
EXCLUDED_DIRS={'.git','__pycache__','.pytest_cache'}
EXCLUDED_SUFFIXES={'.pyc','.pyo','.tmp','.lock'}

def sha(p:Path)->str:
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def included_paths():
    paths=set()
    for p in ROOT.rglob('*'):
        if not p.is_file(): continue
        rel=p.relative_to(ROOT)
        if any(x in EXCLUDED_DIRS for x in rel.parts) or p.suffix in EXCLUDED_SUFFIXES: continue
        if rel.as_posix()==MANIFEST_REL: continue
        paths.add(rel.as_posix())
    return paths

def main():
    mpath=ROOT/MANIFEST_REL
    m=json.loads(mpath.read_text())
    expected=set(m['files']); actual=included_paths()
    missing=sorted(expected-actual); extra=sorted(actual-expected)
    bad=[]
    for rel,digest in m['files'].items():
        p=ROOT/rel
        if not p.exists() or sha(p)!=digest: bad.append(rel)
    gate_results={g:json.loads((ROOT/'results'/'dev'/f'{g}_v4.json').read_text()).get('pass')
                  for g in ('g1','g2','g3','g4','g5')}
    ledger_path=ROOT/'configs'/'seed_use_ledger_v4.json'
    ledger=json.loads(ledger_path.read_text())
    SeedLedger(ledger_path).assert_all_unused()
    audit=json.loads((ROOT/'results'/'dev'/'confirmatory_seed_audit_v4.json').read_text())
    dry=json.loads((ROOT/'results'/'dev'/'g6_dryrun_v4.json').read_text())
    all_unused=all(x.get('status')=='unused' for x in ledger['entries'].values())
    checks={
      'file_set_exact':not missing and not extra,
      'all_sha256_match':not bad,
      'file_count_matches':len(expected)==m.get('file_count'),
      'G1_G5_pass':all(gate_results.values()),
      'confirmatory_seed_audit_pass':audit.get('pass') is True,
      'dry_run_pass':dry.get('checks',{}).get('dry_run_pass') is True,
      'confirmatory_outcomes_not_run':dry.get('confirmatory_outcomes_read') is False,
      'ledger_all_unused':all_unused,
      'ledger_consumed_count_zero':ledger.get('consumed_count')==0,
      'confirmatory_root_count_matches':len(ledger['entries'])==395,
    }
    report={'verification':'AETHER Track B v4 freeze','pass':all(checks.values()),'checks':checks,
      'missing_paths':missing,'unexpected_paths':extra,'hash_mismatches':bad,
      'file_count':len(expected),'confirmatory_roots':len(ledger['entries']),
      'confirmatory_consumed_count':ledger.get('consumed_count')}
    print(json.dumps(report,indent=2))
    if not report['pass']: raise SystemExit(1)
if __name__=='__main__': main()
