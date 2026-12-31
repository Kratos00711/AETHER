from __future__ import annotations
import json, pathlib, secrets, hashlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "configs" / "development_seed_manifest_v4.json"
HIST = [
    pathlib.Path('/mnt/data/TrackB/configs/trackB/development_seed_roots.json'),
    pathlib.Path('/mnt/data/TrackB/reference/AETHER_Complete_Research_Project/AETHER_Research/results/phase9/P9_TEST_SEED_USAGE.json'),
    pathlib.Path('/mnt/data/TrackB/reference/AETHER_Complete_Research_Project/AETHER_Research/prereg/seed_manifest_test.json'),
    pathlib.Path('/mnt/data/TrackB/reference/AETHER_Complete_Research_Project/AETHER_Research/results/phase5/P5_DEV_SEED_MANIFEST.json'),
    pathlib.Path('/mnt/data/TrackB/reference/AETHER_Complete_Research_Project/AETHER_Research/results/phase5/P5_WALLCLOCK_SEED_MANIFEST.json'),
    pathlib.Path('/mnt/data/TrackB/reference/AETHER_Complete_Research_Project/AETHER_Research/results/phase6/P6_DEV_SEED_MANIFEST.json'),
    pathlib.Path('/mnt/data/TrackB/reference/AETHER_Complete_Research_Project/AETHER_Research/results/phase6/P6_EXTENDED_DEV_SEED_MANIFEST.json'),
    pathlib.Path('/mnt/data/TrackB/reference/AETHER_Complete_Research_Project/AETHER_Research/results/phase6/P6_SCIENTIFIC_VALIDATION_SEED_MANIFEST.json'),
    pathlib.Path('/mnt/data/TrackB/reference/AETHER_Complete_Research_Project/AETHER_Research/results/phase7/P7_SHIFT_VALIDATION_SEED_MANIFEST.json'),
]

def collect(obj, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            kl = str(k).lower()
            if kl in {'seed', 'seed_value', 'root_seed'} and isinstance(v, int):
                out.add(v)
            elif kl in {'seeds', 'root_seeds'} and isinstance(v, list):
                out.update(x for x in v if isinstance(x, int))
            collect(v, out)
    elif isinstance(obj, list):
        for v in obj:
            collect(v, out)

historical = set()
used_sources = []
for p in HIST:
    if p.exists():
        try:
            collect(json.loads(p.read_text()), historical)
            used_sources.append(str(p))
        except Exception:
            pass
# Include all legacy TrackB development roots as historical/retired.
p = HIST[0]
counts = {'G1': 256, 'G2': 100, 'G3': 512, 'G4_tune': 16, 'G4_holdout': 16, 'G5_H2': 256, 'G5_H3_H4': 256}
roots = {}
seen = set(historical)
for label, n in counts.items():
    arr=[]
    for i in range(n):
        while True:
            seed = secrets.randbits(63)
            if seed not in seen:
                seen.add(seed)
                break
        arr.append({'root_id': f'v4-{label}-{i+1:04d}', 'seed': seed, 'status': 'fresh_development_unconsumed'})
    roots[label]=arr
manifest = {
  'track': 'AETHER Track B redesign v4',
  'classification': 'development_only',
  'generated_after_gate_spec_freeze': True,
  'gate_spec_tag': 'gate-spec-v4-frozen',
  'entropy_source': 'Python secrets.randbits(63), backed by operating-system cryptographic randomness',
  'counts': counts,
  'historical_seed_sources_scanned': used_sources,
  'historical_unique_seed_values_found': len(historical),
  'overlap_with_historical_seed_values': 0,
  'roots': roots,
}
raw=json.dumps(manifest,indent=2,sort_keys=True).encode()
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_bytes(raw+b'\n')
print(json.dumps({'path':str(OUT),'counts':counts,'historical_unique':len(historical),'new_unique':len(seen)-len(historical),'sha256':hashlib.sha256(raw+b'\n').hexdigest()},indent=2))
