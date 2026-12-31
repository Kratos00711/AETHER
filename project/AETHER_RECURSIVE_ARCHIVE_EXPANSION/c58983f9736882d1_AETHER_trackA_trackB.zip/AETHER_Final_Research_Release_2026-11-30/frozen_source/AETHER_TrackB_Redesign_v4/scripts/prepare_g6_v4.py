from __future__ import annotations
import hashlib, json, secrets, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, write_json
from aether_v4.seed_ledger import seed_fingerprint

LEGACY = Path('/mnt/data/TrackB')

def collect_seed_values(obj, out):
    if isinstance(obj, dict):
        for key, value in obj.items():
            k = str(key).lower()
            if k in {'seed', 'seed_value', 'root_seed'}:
                try: out.add(int(value))
                except (TypeError, ValueError): pass
            elif k in {'seeds', 'root_seeds'} and isinstance(value, list):
                for item in value:
                    try: out.add(int(item))
                    except (TypeError, ValueError): pass
            collect_seed_values(value, out)
    elif isinstance(obj, list):
        for value in obj: collect_seed_values(value, out)

def check_gates():
    for gate in ('g1','g2','g3','g4','g5'):
        path=ROOT/'results'/'dev'/f'{gate}_v4.json'
        data=json.loads(path.read_text())
        if not data.get('pass'):
            raise SystemExit(f'{gate.upper()} has not passed; G6 cannot be prepared')

def main():
    check_gates()
    prereg = ROOT/'prereg'/'trackB_v4_prereg.md'
    if not prereg.exists() or 'Status:** frozen' not in prereg.read_text():
        raise SystemExit('final preregistration must be committed/frozen before seed generation')

    historical=set(); scanned=[]
    for p in sorted(LEGACY.rglob('*.json')):
        try:
            raw=p.read_bytes(); obj=json.loads(raw)
        except Exception: continue
        collect_seed_values(obj,historical)
        scanned.append({'path':str(p),'sha256':hashlib.sha256(raw).hexdigest()})
    dev=json.loads((ROOT/'configs'/'development_seed_manifest_v4.json').read_text())
    dev_rows=[r for group in dev['roots'].values() for r in group]
    dev_seeds={int(r['seed']) for r in dev_rows}
    if len(dev_seeds) != len(dev_rows): raise SystemExit('v4 development seed collision detected')

    specifications={
      'G1':(64,7), 'G2':(100,11), 'G3':(64,7),
      'G5_H2':(64,7), 'G5_H3_H4':(64,7),
    }
    forbidden=set(historical)|dev_seeds
    seen=set(forbidden)
    roots={}; entries={}; all_seeds=[]
    for gate,(n_primary,n_reserve) in specifications.items():
        rows=[]
        for idx in range(n_primary+n_reserve):
            while True:
                seed=secrets.randbits(63)
                if seed not in seen:
                    seen.add(seed); break
            role='primary' if idx<n_primary else 'reserve'
            root_id=f'cf-v4-{gate}-{idx+1:04d}'
            row={'root_id':root_id,'seed':seed,'role':role,'status':'unused'}
            rows.append(row); all_seeds.append(seed)
            entries[root_id]={'gate':gate,'role':role,'seed_sha256':seed_fingerprint(seed),
                              'status':'unused','consumed_at_utc':None,'run_id':None}
        roots[gate]=rows
    manifest={
      'track':'AETHER Track B v4','classification':'confirmatory_seed_plan_only_unconsumed',
      'created_after_frozen_preregistration_and_G1_G5_development_assessment':True,
      'entropy_source':'Python secrets.randbits(63), backed by OS cryptographic randomness',
      'historical_json_files_scanned':len(scanned),
      'historical_unique_seed_values':len(historical),
      'v4_development_roots':len(dev_rows),
      'v4_development_unique_seed_values':len(dev_seeds),
      'confirmatory_root_count':len(all_seeds),
      'confirmatory_unique_seed_count':len(set(all_seeds)),
      'overlap_with_historical_seed_values':len(set(all_seeds)&historical),
      'overlap_with_v4_development_seeds':len(set(all_seeds)&dev_seeds),
      'counts':{g:{'primary':a,'reserve':b,'total':a+b} for g,(a,b) in specifications.items()},
      'roots':roots,
      'note':'No outcomes are attached to these roots. All roots remain unused; do not inspect outcomes before registered execution.'
    }
    if len(all_seeds)!=len(set(all_seeds)) or manifest['overlap_with_historical_seed_values'] or manifest['overlap_with_v4_development_seeds']:
        raise SystemExit('confirmatory seed disjointness failed')
    manifest_path=ROOT/'configs'/'confirmatory_seed_manifest_v4.json'
    write_json(manifest_path,manifest)
    manifest_sha=hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    ledger={
      'track':'AETHER Track B v4','classification':'one_shot_confirmatory_seed_ledger',
      'manifest_path':'configs/confirmatory_seed_manifest_v4.json',
      'manifest_sha256':manifest_sha,'total_roots':len(entries),'consumed_count':0,
      'entries':entries,
      'policy':'Each root ID may be consumed once. Root status is atomically changed before execution. Reserve roots require an explicit retirement record for their primary predecessor.'
    }
    write_json(ROOT/'configs'/'seed_use_ledger_v4.json',ledger)
    print(json.dumps({'manifest_sha256':manifest_sha,'confirmatory_roots':len(all_seeds),
      'historical_files_scanned':len(scanned),'historical_unique_seeds':len(historical),
      'development_roots':len(dev_rows),'development_unique_seeds':len(dev_seeds),
      'overlap_historical':manifest['overlap_with_historical_seed_values'],
      'overlap_development':manifest['overlap_with_v4_development_seeds'],
      'all_unused':True},indent=2))

if __name__=='__main__': main()
