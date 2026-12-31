"""Fail-closed analysis for the preregistered local BMPS/depth-2 panel.

This module creates no seeds and runs no experiment. The CLI accepts only an
explicitly authorized confirmatory bundle; unit tests use the in-memory
non-confirmatory fixture path.
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from scipy.stats import t
ARMS=(2,3,4,5)
COSTS=(1e-4,10**(-3.5),1e-3,10**(-2.5),1e-2,10**(-1.5),1e-1)
DELTA_MIN=0.01

def _holm(pvalues):
    order=sorted(range(len(pvalues)),key=lambda i:pvalues[i]); out=[0.0]*len(pvalues); running=0.0; m=len(pvalues)
    for rank,i in enumerate(order):
        running=max(running,min(1.0,(m-rank)*float(pvalues[i])))
        out[i]=running
    return out

def _require_effective_gates(gate_index):
    """Refuse confirmatory analysis until the project gate record is effective."""
    if gate_index.get('overall_stage2_status') == 'OPEN_NOT_FROZEN':
        raise ValueError('Stage 2 is open; confirmatory analysis is not authorized')
    if gate_index.get('confirmatory_seed_generation_authorized') is not True:
        raise ValueError('gate index does not authorize confirmatory seed generation')
    gates={g.get('gate'):g.get('status','') for g in gate_index.get('gates',[])}
    for name in ('P7','P8','P9'):
        if not gates.get(name,'').startswith('CLOSED'):
            raise ValueError(f'{name} is not closed in the gate index')
    if not gates.get('P11','').startswith('EFFECTIVE'):
        raise ValueError('P11 is not effective in the gate index')

def _validate(payload, *, expected_n, enforce_confirmatory):
    if not isinstance(payload,dict) or not isinstance(payload.get('outcome_rows'),list):
        raise ValueError('input must contain outcome_rows')
    if enforce_confirmatory:
        if payload.get('classification')!='confirmatory_bmps_depth2_panel' or payload.get('confirmatory_authorization') is not True:
            raise ValueError('confirmatory analysis requires an authorized confirmatory_bmps_depth2_panel bundle')
        binding=payload.get('analysis_rng_binding')
        if not isinstance(binding,dict) or binding.get('role')!='bootstrap' or binding.get('purpose')!='bmps_confirmatory_stratified_bootstrap':
            raise ValueError('analysis bootstrap stream must be declared in the confirmatory seed manifest')
        digest=payload.get('manifest_sha256')
        if not isinstance(digest,str) or len(digest)!=64 or any(c not in '0123456789abcdef' for c in digest):
            raise ValueError('authorized input must bind a SHA-256 seed manifest')
        protocol_digest=payload.get('protocol_sha256')
        if not isinstance(protocol_digest,str) or len(protocol_digest)!=64 or any(c not in '0123456789abcdef' for c in protocol_digest):
            raise ValueError('authorized input must bind the frozen protocol SHA-256')
    if payload.get('arms')!=list(ARMS):
        raise ValueError('arm-count grid differs from the predeclared grid')
    costs=payload.get('costs')
    if not isinstance(costs,list) or len(costs)!=len(COSTS) or any(abs(float(a)-b)>1e-12 for a,b in zip(costs,COSTS)):
        raise ValueError('cost grid differs from the predeclared local grid')
    groups={(k,c):[] for k in ARMS for c in COSTS}
    for row in payload['outcome_rows']:
        k=int(row['arms']); c=float(row['cost'])
        if (k,c) not in groups: raise ValueError(f'unregistered arm/cost cell: {(k,c)}')
        bmps=float(row['bmps_posterior_expected_net_reward']); depth=float(row['depth2_posterior_expected_net_reward'])
        latent_b=float(row['bmps_latent_world_net_reward']); latent_d=float(row['depth2_latent_world_net_reward'])
        if not np.all(np.isfinite([bmps,depth,latent_b,latent_d])): raise ValueError('non-finite outcome; do not drop incomplete pairs')
        d=depth-bmps
        if abs(d-float(row['paired_depth2_minus_bmps']))>1e-12: raise ValueError('stored paired difference does not match raw paired outcomes')
        groups[(k,c)].append((str(row['world_sha256']),d,latent_d-latent_b))
    for cell,rows in groups.items():
        if len(rows)!=expected_n: raise ValueError(f'incomplete cell {cell}: expected {expected_n} paired worlds; got {len(rows)}')
        hashes=[r[0] for r in rows]
        if len(set(hashes))!=expected_n: raise ValueError(f'duplicate paired-world identity in {cell}')
    return groups

def _stratified_bootstrap(strata, *, rng, reps):
    n=len(strata[0]); cells=len(strata); means=np.asarray([x.mean() for x in strata]); estimate=float(means.mean())
    null_noise=np.empty(reps,dtype=float); cursor=0; batch=1000
    for start in range(0,reps,batch):
        size=min(batch,reps-start); noise=np.zeros(size,dtype=float)
        for x,mu in zip(strata,means):
            ix=rng.integers(0,n,size=(size,n)); noise+=(x[ix].mean(axis=1)-mu)/cells
        null_noise[start:start+size]=noise
    boot=estimate+null_noise
    return estimate,boot,null_noise

def analyze_payload(payload, *, bootstrap_seed, bootstrap_replicates=10_000,
                    expected_n=2000, enforce_confirmatory=True):
    if isinstance(bootstrap_seed,bool) or not isinstance(bootstrap_seed,int) or bootstrap_seed<0:
        raise ValueError('bootstrap_seed must be an explicit non-negative integer from the analysis manifest')
    if isinstance(bootstrap_replicates,bool) or not isinstance(bootstrap_replicates,int) or bootstrap_replicates<1000:
        raise ValueError('bootstrap_replicates must be an integer >= 1000')
    groups=_validate(payload,expected_n=expected_n,enforce_confirmatory=enforce_confirmatory)
    if enforce_confirmatory and int(payload['analysis_rng_binding'].get('seed',-1))!=bootstrap_seed:
        raise ValueError('bootstrap_seed must match the manifest-bound bootstrap root')
    rng=np.random.Generator(np.random.PCG64(bootstrap_seed)); summaries={}; primary_ps=[]
    for metric,ix in [('posterior_expected_net_reward',1),('latent_world_net_reward',2)]:
        by_arm={}; ps=[]
        for k in ARMS:
            strata=[np.asarray([r[ix] for r in groups[(k,c)]],dtype=float) for c in COSTS]
            est,boot,noise=_stratified_bootstrap(strata,rng=rng,reps=bootstrap_replicates)
            point_ci=np.quantile(boot,[.025,.975]); family_ci=np.quantile(boot,[.00625,.99375])
            variances=np.asarray([np.var(x,ddof=1)/len(x) for x in strata]); se=float(np.sqrt(variances.sum()/len(strata)**2))
            denom=sum((v*v)/(len(strata[0])-1) for v in variances)
            df=float(variances.sum()**2/denom) if denom else float('inf')
            stat=est/se if se else (0.0 if est==0 else np.sign(est)*float('inf'))
            p=float(2*t.sf(abs(stat),df)) if np.isfinite(df) else (0.0 if est else 1.0)
            # Centered stratified bootstrap two-sided test; plus-one correction.
            bp=float((1+np.count_nonzero(np.abs(noise)>=abs(est)))/(bootstrap_replicates+1))
            by_arm[str(k)]={'estimate':est,'bootstrap_ci95_pointwise':[float(x) for x in point_ci],
                'bootstrap_ci98_75_family_bonferroni_four_arms':[float(x) for x in family_ci],
                'satterthwaite_se':se,'satterthwaite_df':df,'welch_t_statistic':float(stat),
                'welch_two_sided_p':p,'centered_stratified_bootstrap_two_sided_p':bp,
                'stratum_means':[float(x.mean()) for x in strata],
                'stratum_sd':[float(x.std(ddof=1)) for x in strata]}
            ps.append(bp)
        adjusted=_holm(ps)
        for i,k in enumerate(ARMS):by_arm[str(k)]['holm_adjusted_bootstrap_p']=adjusted[i]
        summaries[metric]=by_arm
        if metric=='posterior_expected_net_reward':primary_ps=adjusted
    primary=summaries['posterior_expected_net_reward']
    decisions={}
    for k in ARMS:
        x=primary[str(k)];lo=x['bootstrap_ci98_75_family_bonferroni_four_arms'][0]
        decisions[str(k)]={'holm_reject_zero_at_family_alpha_0_05':x['holm_adjusted_bootstrap_p']<.05,
            'estimate_meets_delta_min_0_01':x['estimate']>=DELTA_MIN,
            'supports_practically_relevant_superiority':x['holm_adjusted_bootstrap_p']<.05 and lo>0 and x['estimate']>=DELTA_MIN}
    return {'schema':'aether.bmps-confirmatory-analysis.v951','classification':'confirmatory_only_if_authorized_input_passes_fail_closed_validation' if enforce_confirmatory else 'synthetic_test_fixture_only',
        'protocol_sha256':payload.get('protocol_sha256'),'seed_manifest_sha256':payload.get('manifest_sha256'),
        'expected_pairs_per_arm_cost_cell':expected_n,'observed_paired_worlds':len(payload['outcome_rows']),
        'arms':list(ARMS),'costs':list(COSTS),'primary_estimand':'equal-weight mean of seven cost-stratified paired posterior-expected net-reward differences, depth2 minus BMPS, within each arm count',
        'primary_metric':'posterior_expected_net_reward','secondary_metric':'latent_world_net_reward descriptive; no secondary superiority decision',
        'bootstrap':{'replicates':bootstrap_replicates,'seed':bootstrap_seed,'rng':'PCG64 supplied by separate analysis manifest','ci_pointwise':.95,'family_ci_four_arms':.9875},
        'analysis_rng_binding':payload.get('analysis_rng_binding'),
        'mde_minimum_practically_relevant_difference':DELTA_MIN,'primary_multiplicity':'Holm, four arm-count tests, two-sided family alpha 0.05','primary_summaries':primary,
        'secondary_summaries_descriptive':summaries['latent_world_net_reward'],'decisions':decisions,
        'failure_policy':'fail closed on any missing/non-finite/duplicate pair or incomplete cell; no replacement and no silent pair deletion',
        'limitations':['The script does not authorize a run or create seeds.','Development pilot data are not eligible for confirmatory inference.','Resource parity, seed lineage and effective P11 are separate gates.']}

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--seed-manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--bootstrap-seed',type=int,required=True);p.add_argument('--bootstrap-replicates',type=int,default=10000);a=p.parse_args()
    raw=a.input.read_bytes();payload=json.loads(raw);manifest=json.loads(a.seed_manifest.read_text(encoding='utf-8'))
    gate_path=Path(__file__).resolve().parents[4]/'AETHER_STAGE2_GATE_EVIDENCE_INDEX.json'
    if not gate_path.is_file():
        raise ValueError('project gate evidence index is missing; refusing confirmatory analysis')
    _require_effective_gates(json.loads(gate_path.read_text(encoding='utf-8')))
    from aether_v6.confirmatory_manifest_guard_v938 import canonical_sha256
    if canonical_sha256(manifest)!=payload.get('manifest_sha256'):
        raise ValueError('input seed-manifest hash does not match the authorized manifest')
    binding=payload.get('analysis_rng_binding',{}); roots=manifest.get('roots',[])
    root=next((r for r in roots if r.get('root_id')==binding.get('root_id')),None)
    role=(root or {}).get('rng_role',(root or {}).get('role'))
    if root is None or role!='bootstrap' or root.get('seed')!=a.bootstrap_seed:
        raise ValueError('bootstrap root/role/seed is not present in the bound confirmatory manifest')
    result=analyze_payload(payload,bootstrap_seed=a.bootstrap_seed,bootstrap_replicates=a.bootstrap_replicates)
    result['input_sha256']=hashlib.sha256(raw).hexdigest();result['analysis_script_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'output':str(a.output),'classification':result['classification'],'n':result['observed_paired_worlds']},indent=2))
if __name__=='__main__':main()



