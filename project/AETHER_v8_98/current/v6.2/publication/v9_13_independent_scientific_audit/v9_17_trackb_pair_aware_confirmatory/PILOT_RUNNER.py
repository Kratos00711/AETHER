import importlib.util, secrets, json, hashlib, zipfile, math
from pathlib import Path
import numpy as np
from scipy.stats import nct, t
from scipy.optimize import brentq
root=Path('/mnt/data/aether_work/AETHER_v8_98/current/v6.2/publication/v9_13_independent_scientific_audit')
spec=importlib.util.spec_from_file_location('rep',root/'run_independent_replication.py')
rep=importlib.util.module_from_spec(spec); spec.loader.exec_module(rep)
# Collect known historical H3/H4 roots and the existing prospective manifest if present.
used=set()
raw=json.loads((root/'results'/'H3_H4_raw.json').read_text())
used.update(int(r['root_seed']) for r in raw['rows'] if 'root_seed' in r)
manifest=root/'V9_13_REPLICATION_SEED_MANIFEST.json'
if manifest.exists():
    m=json.loads(manifest.read_text())
    for vals in m.get('groups',{}).values(): used.update(map(int,vals))
# OS entropy, disjoint from the directly relevant historical/replication seeds.
seeds=[]
while len(seeds)<100:
    s=secrets.randbits(63)
    if s not in used and s not in seeds: seeds.append(s)
rows=[rep.g3(s) for s in seeds]
d=np.array([r['dynamic']-r['fixed_prior'] for r in rows],float)
# Hide sign and treatment identity; only variance is released for planning.
global_blind_sign=1 if secrets.randbits(1) else -1
blind=d*global_blind_sign
sd=float(blind.std(ddof=1))
# Exact noncentral-t power for a two-sided paired t test.
def power(n,delta):
    df=n-1; nc=delta*math.sqrt(n)/sd; crit=t.ppf(.975,df)
    return float(nct.sf(crit,df,nc)+nct.cdf(-crit,df,nc))
def n_for(delta):
    for n in range(2,100000):
        if power(n,delta)>=.8:return n
    return None
out={
 'classification':'blinded_variance_only_pilot_nonconfirmatory',
 'pilot_n':len(seeds), 'pilot_seed_values':seeds,
 'seed_entropy':'Python secrets.randbits(63) (OS-backed cryptographic randomness)',
 'disjointness_check':'checked against the 64 H3/H4 historical roots and available v9.13 seed manifest; not a complete archive-wide raw-seed scan',
 'method_labels_blinded':'single random global A/B label swap applied to all paired differences; paired SD invariant, sign and mean withheld',
 'paired_sd_blinded':sd,
 'sample_size_sensitivity':{str(delta):n_for(delta) for delta in [.005,.01,.015,.02,.025,.03]},
 'power_method':'two-sided paired t-test, alpha=.05, 80% power, noncentral-t calculation',
 'note':'No confirmatory seed family generated; no treatment mean, effect direction, CI, or p-value reported.'}
outp=root/'results'/'v9_17_trackb_blinded_variance_pilot.json'
outp.write_text(json.dumps(out,indent=2)+'\n')
# private computation log is not emitted in report; record hash only.
print(json.dumps({k:v for k,v in out.items() if k!='pilot_seed_values'},indent=2))
print('pilot_file_sha256',hashlib.sha256(outp.read_bytes()).hexdigest())
