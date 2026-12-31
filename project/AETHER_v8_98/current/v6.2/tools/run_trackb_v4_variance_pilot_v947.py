"""Fixed-root development variance pilot for corrected G4; never calls main()."""
from __future__ import annotations
import hashlib, importlib.util, json, math
from pathlib import Path
import numpy as np
from scipy.stats import chi2, nct, t
from aether_v6.development_rng_manifest_v945 import DevelopmentManifestBoundRNGServiceV945, canonical_development_manifest_sha256
from aether_v6.rng_handoff_registry_v944 import SQLiteUInt32HandoffRegistry
from aether_v6.rng_manifest_bindings_v944 import ManifestRNGBindingsV944

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'publication'/'development_pilots'/'v947_trackb_variance'
SOURCE=ROOT/'publication'/'v9_13_independent_scientific_audit'/'run_corrected_g4.py'
INVENTORY=ROOT.parents[2]/'AETHER_COMPLETE_SEED_CANDIDATE_INVENTORY.json'
BMPS_MANIFEST=ROOT/'publication'/'development_pilots'/'v947_bmps_depth2_variance'/'DEVELOPMENT_ONLY_MANIFEST.json'
PROTOCOL_SHA=hashlib.sha256(b'v9.17 TrackB corrected-G4 dynamic-vs-fixed-prior development variance pilot').hexdigest()
BASE_SEED=9_480_000_000
N=64

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    spec=importlib.util.spec_from_file_location('trackb_corrected_g4_dev_source',SOURCE)
    src=importlib.util.module_from_spec(spec); spec.loader.exec_module(src)
    inv=json.loads(INVENTORY.read_text(encoding='utf-8'))
    used={str(x.get('value')) for x in inv.get('explicit_seed_literals',[])}
    prior=json.loads(BMPS_MANIFEST.read_text(encoding='utf-8'))
    used.update(str(x['seed']) for x in prior['roots'])
    roots=[]
    for i in range(N):
        seed=BASE_SEED+i
        if str(seed) in used: raise RuntimeError(f'exact literal collision for development root {seed}')
        used.add(str(seed)); roots.append({'root_id':f'trackb-v947-dev-root-{i:03d}','rng_role':'environment','seed':seed})
    manifest={'schema':'aether.synthetic-development-rng-manifest.v1','classification':'development_synthetic_only','execution_stage':'development','manifest_id':'aether-v947-trackb-variance-dev-only','protocol_sha256':PROTOCOL_SHA,'confirmatory_authorization':False,'seed_source':'caller_supplied_fixed_synthetic_values','roots':roots}
    mh=canonical_development_manifest_sha256(manifest)
    (OUT/'DEVELOPMENT_ONLY_MANIFEST.json').write_text(json.dumps({**manifest,'manifest_sha256':mh},indent=2)+'\n',encoding='utf-8')
    service=DevelopmentManifestBoundRNGServiceV945.from_synthetic_manifest(manifest,expected_manifest_sha256=mh,expected_protocol_sha256=PROTOCOL_SHA)
    bindings=ManifestRNGBindingsV944(service,SQLiteUInt32HandoffRegistry(OUT/'uint32_handoffs.sqlite'))
    old=json.loads((ROOT/'publication'/'v9_13_independent_scientific_audit'/'results'/'corrected_G4_results.json').read_text(encoding='utf-8'))
    weight=float(old['selected_signal_weight'])
    rows=[]
    for i,row in enumerate(roots):
        seed,handoff=bindings.uint32_seed(root_id=row['root_id'],role='environment',purpose='trackb-public-world')
        high,pos=src.root(seed); dyn=src.choices(pos,weight); fixed=src.prior()
        rd=float(src.ret(high,dyn)); rf=float(src.ret(high,fixed))
        rows.append({'replicate':i,'root_id':row['root_id'],'handoff_sha256':hashlib.sha256(json.dumps(handoff,sort_keys=True).encode()).hexdigest(),'dynamic_reward':rd,'pair_aware_fixed_prior_reward':rf,'paired_difference_dynamic_minus_fixed':rd-rf})
    dif=np.array([r['paired_difference_dynamic_minus_fixed'] for r in rows],float)
    sd=float(dif.std(ddof=1)); upper=sd*math.sqrt((N-1)/chi2.ppf(.05,N-1)); sensitivity=[]
    for alpha in (.05,.0125):
        for delta in (.01,.02,.03,.05):
            sizes={}
            for target in (.8,.9):
                nn=2
                while nn<100000:
                    df=nn-1; crit=t.ppf(1-alpha/2,df); nc=delta*math.sqrt(nn)/upper
                    if nct.sf(crit,df,nc)+nct.cdf(-crit,df,nc)>=target: break
                    nn+=1
                sizes[str(target)]=nn
            sensitivity.append({'alpha':alpha,'delta_sensitivity_only':delta,'n_for_power':sizes})
    result={'schema':'aether.trackb-development-variance-pilot.v947','classification':'development_only_variance_pilot_not_confirmatory','source_path':SOURCE.relative_to(ROOT).as_posix(),'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'manifest_sha256':mh,'inventory_sha256':hashlib.sha256(INVENTORY.read_bytes()).hexdigest(),'inventory_exact_literal_overlap':0,'n_pairs':N,'dynamic_weight_fixed_from_prior_tuning':weight,'primary_outcome':'per-root parity reward; dynamic minus pair-aware fixed prior','paired_sd':sd,'one_sided_95pct_upper_sd_bound':upper,'sensitivities':sensitivity,'outcome_rows':rows,'rng_audit':bindings.audit_record(),'limitations':['The source module was imported but main() and its secret-seed allocator were never called.','Prior tuned weight is held fixed; pilot does not retune it.','Fixed development roots were exact-literal screened; transformed-stream disjointness is not proven.','Effect sizes are sensitivity scenarios, not selected MDEs.','One configuration and 64 roots do not establish variance stability across all strata.','This estimates corrected-G4 dynamic vs fixed-prior, not frozen H2 fixed-three-query.','No confirmatory seed or experiment was generated or run.']}
    out=OUT/'DEVELOPMENT_VARIANCE_RESULT.json'
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'output':str(out),'n_pairs':N,'paired_sd':sd,'upper_sd':upper,'literal_overlap':0,'handoffs':bindings.audit_record()['legacy_uint32_handoff_count'],'confirmatory_authorization':False},indent=2))

if __name__=='__main__': main()
