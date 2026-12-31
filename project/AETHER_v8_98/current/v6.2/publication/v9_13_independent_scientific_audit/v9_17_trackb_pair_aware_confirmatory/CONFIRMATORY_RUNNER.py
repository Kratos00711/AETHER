from pathlib import Path
import json, hashlib, secrets, importlib.util, math, platform, sys
from datetime import datetime, timezone
import numpy as np
from scipy.stats import t as student_t

base=Path('/mnt/data/aether_work/AETHER_v8_98/current/v6.2/publication/v9_13_independent_scientific_audit')
res=base/'results'; res.mkdir(exist_ok=True)
archive_seeds=set(json.loads(Path('/mnt/data/aether_work/archive_seed_values.json').read_text()))
pilot=json.loads((res/'v9_17_trackb_blinded_variance_pilot.json').read_text())
pilot_seeds=set(map(int,pilot['pilot_seed_values']))
N=206; MDE=.01; ALPHA=.05; POWER=.80; BOOT=10000
# Freeze amendment before confirmatory seed generation.
protocol=base/'v9_17_trackb_pair_aware_confirmatory_protocol.md'
text='''# AETHER v9.17 — Track B pair-aware fixed-allocation confirmatory protocol\n\n**Status:** FROZEN FOR INTERNAL CONFIRMATORY EXECUTION; user authorized execution on 2026-12-06.\n**Active line:** `current/v6.2`\n**Parent:** v9.16 prospective comparator protocol candidate.\n\n## Primary comparison\nAETHER adaptive allocation versus pair-aware fixed-prior allocation on the unchanged Track B v4 four-project shared-query task. The fixed comparator selects the three projects with highest prior stake-weighted value before screen observations; with the registered equal priors and stakes `(1.0, 1.1, 0.9, 1.2)`, the selected set is `{0,1,3}`. AETHER selects three projects from policy-visible screen observations and stakes. Both methods complete both diagnostics for each selected project, so the registered query-cost term is equal and cancels in the paired contrast.\n\n## Estimand and outcome\nIndependent unit: one fresh root. Primary paired contrast: `Delta = R_AETHER - R_pair_fixed`. For each completed project, evaluator expected terminal parity accuracy is `0.5 + 0.5*(2q-1)^2`, where `q=0.99` for latent high-quality and `q=0.51` for latent low-quality projects; uncompleted projects receive chance accuracy `0.5`. Project rewards are stake-weighted and normalized by total stake. Subtract the registered cost for six diagnostic queries. Since both methods complete three projects and perform six diagnostics, cost is identical and cancels exactly in `Delta`; the absolute net reward is still defined with this cost. Latent quality is evaluator-only and never enters either policy's allocation decision.\n\n## Sample size and power\nA 100-root, OS-entropy-seeded, non-confirmatory blinded variance-only pilot was run on disjoint roots. A single global random A/B label swap concealed contrast direction while preserving paired SD. Blinded paired SD: `0.05091177310443693`. Planning target: detect an absolute paired mean difference of `0.01` with two-sided alpha `0.05` and 80% power using the noncentral-t paired-test calculation. Required N: **206 independent roots**. The 0.01 value is a design MDE for power planning, not a post-hoc practical-significance threshold; all estimates and intervals will be reported without thresholding. Pilot roots are excluded from confirmatory analysis.\n\n## Analysis\nPrimary estimate: mean paired difference. Primary interval: two-sided 95% percentile paired bootstrap, 10,000 resamples. Paired two-sided t-test is sensitivity analysis. Report raw paired differences, sample SD, per-arm means, and all failures. Superiority is supported only if the 95% CI lower endpoint is strictly above zero. No interim peeking or sample-size extension.\n\n## Randomization and integrity\nGenerate 206 fresh OS-entropy 63-bit root seeds only after this protocol is written. Seeds must be unique and disjoint from all integer seed fields extracted from 2,047 JSON artifacts in the v9.17 parent archive (51,531 archived seed integers) and from all 100 pilot seeds. Save and hash the seed manifest before execution. Preserve all rows and script/environment fingerprints.\n\n## Scope limits\nThis is an internal confirmatory comparison on Track B v4 only. It does not establish external validity or superiority over BMPS, Dynamic VOC, or BBRL. No other panel is included.\n'''
protocol.write_text(text)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
# Generate and freeze seed manifest.
seeds=[]
while len(seeds)<N:
    s=secrets.randbits(63)
    if s not in archive_seeds and s not in pilot_seeds and s not in seeds: seeds.append(s)
manifest={'classification':'fresh_trackB_pair_aware_confirmatory_seed_manifest','created_utc':datetime.now(timezone.utc).isoformat(),'entropy':'secrets.randbits(63), OS-backed','n_roots':N,'seeds':seeds,'unique':len(set(seeds))==N,'disjoint_archived_seed_integers':not bool(set(seeds)&archive_seeds),'disjoint_pilot':not bool(set(seeds)&pilot_seeds),'archive_scan_json_files':2047,'archive_seed_integer_count':len(archive_seeds),'protocol_sha256':sha(protocol),'pilot_sha256':sha(res/'v9_17_trackb_blinded_variance_pilot.json')}
mp=res/'v9_17_trackb_confirmatory_seed_manifest.json'; mp.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
# Import standalone implementation and execute frozen G3 task evaluator.
spec=importlib.util.spec_from_file_location('rep',base/'run_independent_replication.py'); rep=importlib.util.module_from_spec(spec); spec.loader.exec_module(rep)
rows=[rep.g3(s) for s in seeds]
d=np.array([r['dynamic']-r['fixed_prior'] for r in rows],float)
rng=np.random.default_rng(917206)
boot=d[rng.integers(0,len(d),size=(BOOT,len(d)))].mean(axis=1)
mean=float(d.mean()); sd=float(d.std(ddof=1)); se=sd/math.sqrt(N); tstat=mean/se
ci=[float(np.quantile(boot,.025)),float(np.quantile(boot,.975))]
p=float(2*student_t.sf(abs(tstat),N-1))
# Pairwise cost cancellation is explicit: 3 selected projects x 2 diagnostic queries x registered cost.
COST=.03; qcount=6; cost=qcount*COST
out={'classification':'fresh_internal_confirmatory_trackB_pair_aware_comparison','protocol_sha256':sha(protocol),'seed_manifest_sha256':sha(mp),'source_script_sha256':sha(base/'run_independent_replication.py'),'environment':{'python':sys.version,'platform':platform.platform(),'numpy':np.__version__},'n_roots':N,'query_cost_per_query':COST,'queries_per_policy':qcount,'cost_per_policy':cost,'cost_difference':0.0,'aether_mean_net_reward':float(np.mean([r['dynamic'] for r in rows])-cost),'pair_fixed_mean_net_reward':float(np.mean([r['fixed_prior'] for r in rows])-cost),'paired_difference_mean':mean,'paired_difference_sd':sd,'paired_bootstrap_ci95_percentile':ci,'bootstrap_replicates':BOOT,'bootstrap_seed':917206,'paired_t':tstat,'df':N-1,'p_two_sided':p,'superiority_ci_lower_gt_zero':ci[0]>0,'pilot_excluded':True,'pilot_n':100,'all_rows_retained':True,'raw_rows':rows}
rp=res/'v9_17_trackb_confirmatory_raw_and_analysis.json'; rp.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='raw_rows'},indent=2))
print('protocol_sha256',sha(protocol),'manifest_sha256',sha(mp),'result_sha256',sha(rp))
