from __future__ import annotations
import json, pathlib, hashlib
from common import ROOT, write_json

legacy_root=pathlib.Path('/mnt/data/TrackB')
historical=set(); scanned=[]
def collect(obj):
    if isinstance(obj,dict):
        for k,v in obj.items():
            kl=str(k).lower()
            if kl in {'seed','seed_value','root_seed'}:
                try: historical.add(int(v))
                except Exception: pass
            elif kl in {'seeds','root_seeds'} and isinstance(v,list):
                for x in v:
                    try: historical.add(int(x))
                    except Exception: pass
            collect(v)
    elif isinstance(obj,list):
        for x in obj: collect(x)
for p in sorted(legacy_root.rglob('*.json')):
    try:
        raw=p.read_bytes(); data=json.loads(raw)
    except Exception:
        continue
    collect(data)
    scanned.append({'path':str(p),'sha256':hashlib.sha256(raw).hexdigest()})
manifest=json.loads((ROOT/'configs'/'development_seed_manifest_v4.json').read_text())
dev_roots=[x for rows in manifest['roots'].values() for x in rows]
dev_seeds=[int(x['seed']) for x in dev_roots]
ids=[x['root_id'] for x in dev_roots]
overlap=sorted(set(dev_seeds)&historical)
report={
 'classification':'integrity_precheck','legacy_json_files_scanned':len(scanned),
 'legacy_unique_seed_values':len(historical),'v4_development_roots':len(dev_roots),
 'v4_development_unique_seed_values':len(set(dev_seeds)),
 'v4_development_unique_root_ids':len(set(ids)),
 'overlap_with_all_scanned_legacy_json_seed_values':len(overlap),
 'cross_gate_v4_development_seed_collisions':len(dev_seeds)-len(set(dev_seeds)),
 'pass':len(overlap)==0 and len(set(dev_seeds))==len(dev_seeds) and len(set(ids))==len(ids),
 'scanned_legacy_files':scanned,
}
write_json(ROOT/'results'/'dev'/'seed_disjointness_audit_v4.json',report)
print(json.dumps({k:v for k,v in report.items() if k!='scanned_legacy_files'},indent=2))
