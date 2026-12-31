from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, write_json
from prepare_g6_v4 import LEGACY, collect_seed_values

historical=set(); files=[]
for p in sorted(LEGACY.rglob('*.json')):
    try:
        raw=p.read_bytes(); obj=json.loads(raw)
    except Exception: continue
    collect_seed_values(obj,historical)
    files.append({'path':str(p),'sha256':hashlib.sha256(raw).hexdigest()})

dev=json.loads((ROOT/'configs'/'development_seed_manifest_v4.json').read_text())
dev_rows=[r for group in dev['roots'].values() for r in group]
dev_seeds={int(x['seed']) for x in dev_rows}
manifest_path=ROOT/'configs'/'confirmatory_seed_manifest_v4.json'
ledger_path=ROOT/'configs'/'seed_use_ledger_v4.json'
manifest=json.loads(manifest_path.read_text()); ledger=json.loads(ledger_path.read_text())
rows=[x for group in manifest['roots'].values() for x in group]
seeds=[int(x['seed']) for x in rows]; ids=[x['root_id'] for x in rows]
ledger_ids=set(ledger['entries'])
manifest_sha=hashlib.sha256(manifest_path.read_bytes()).hexdigest()
unused=all(x.get('status')=='unused' for x in rows) and all(x.get('status')=='unused' for x in ledger['entries'].values())
report={
 'classification':'G6_confirmatory_seed_integrity_audit','legacy_json_files_scanned':len(files),
 'legacy_unique_seed_values':len(historical),'v4_development_roots':len(dev_rows),
 'v4_development_unique_seeds':len(dev_seeds),'confirmatory_roots':len(rows),
 'confirmatory_unique_seed_values':len(set(seeds)),'confirmatory_unique_root_ids':len(set(ids)),
 'overlap_with_legacy':len(set(seeds)&historical),'overlap_with_v4_development':len(set(seeds)&dev_seeds),
 'manifest_ledger_root_id_match':set(ids)==ledger_ids,
 'manifest_sha256':manifest_sha,'ledger_manifest_sha256_match':ledger.get('manifest_sha256')==manifest_sha,
 'confirmatory_roots_all_unused':unused,'confirmatory_consumed_count':ledger.get('consumed_count'),
 'pass':(len(seeds)==len(set(seeds)) and len(ids)==len(set(ids)) and not(set(seeds)&historical)
         and not(set(seeds)&dev_seeds) and set(ids)==ledger_ids
         and ledger.get('manifest_sha256')==manifest_sha and unused and ledger.get('consumed_count')==0),
 'scanned_legacy_files':files,
}
write_json(ROOT/'results'/'dev'/'confirmatory_seed_audit_v4.json',report)
print(json.dumps({k:v for k,v in report.items() if k!='scanned_legacy_files'},indent=2))
if not report['pass']: raise SystemExit(1)
