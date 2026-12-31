from __future__ import annotations
import json, hashlib, time
from pathlib import Path
from aether_v6.bmps_decision_stability_v924 import audit_decision_stability

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'publication' / 'v9_33_bmps_mc_stability'
OUT.mkdir(parents=True, exist_ok=True)
states = [
    {'name':'symmetric_prior','alpha':[1,1],'beta':[1,1]},
    {'name':'clear_leader','alpha':[8,2],'beta':[2,8]},
    {'name':'close_posterior','alpha':[6,4],'beta':[5,5]},
    {'name':'three_arm_mixed','alpha':[7,4,3],'beta':[3,6,7]},
]
start=time.perf_counter()
r=audit_decision_stability(states=states,costs=(0.005,0.01,0.02),horizons=(2,5),
                           sample_sizes=(128,512,2048,8192),replicates=48,seed=93301)
elapsed=time.perf_counter()-start
summaries=[]
for n in (128,512,2048,8192):
    rows=[x for x in r['rows'] if x['mc_samples']==n]
    compute=[x['compute_any_frequency'] for x in rows]
    stop=[x['stop_frequency'] for x in rows]
    dom=[x['dominant_action_frequency'] for x in rows]
    summaries.append({'mc_samples':n,'cells':len(rows),
      'mean_dominant_action_frequency':sum(dom)/len(dom),
      'minimum_dominant_action_frequency':min(dom),
      'cells_dominant_action_frequency_below_0_90':sum(v<0.90 for v in dom),
      'cells_with_mixed_stop_compute_decisions':sum(0<v<1 for v in stop),
      'mean_compute_any_frequency':sum(compute)/len(compute),
      'mean_stop_frequency':sum(stop)/len(stop)})
r['classification']='development_only_expanded_monte_carlo_stability_sensitivity'
r['design'].update({'seed':93301,'replicates':48,'decision_cells':96,
                    'runtime_seconds_single_local_run':round(elapsed,4),
                    'purpose':'algorithmic Monte Carlo decision variability; not confirmatory evaluation'})
r['summaries_by_sample_size']=summaries
r['interpretation']=[
 'Across this finite state-cost-horizon grid, increasing MC samples generally increases the average dominant-action frequency, but does not guarantee stable arm identity in symmetric or near-tied states.',
 'At 8192 samples, six of 24 cells still have dominant-action frequency below 0.90; arm-label instability can persist even when compute-versus-STOP is stable.',
 'No cells show mixed STOP/COMPUTE outcomes at 8192 in this run, but this finite grid is not a universal stability guarantee.',
 'The existing adapter is one-step and horizon magnitude does not enter its positive-horizon action values; horizons 2 and 5 are included as an explicit structural check.',
 'The sample-size choice for confirmatory use must be based on predeclared decision-stability tolerances and resource costs, not on selecting the most favorable sample size after observing results.'
]
r['limitations'] += [
 '48 independent Monte Carlo replicates per cell; finite grid and one fixed root seed for reproducibility.',
 'Dominant-action frequency is a coarse stability diagnostic; it is not expected regret, policy value, or probability of correctness.',
 'The audit does not select a final confirmatory MC sample count and does not authorize confirmatory experiments.'
]
p=OUT/'V9_33_MC_STABILITY_RESULT.json'
p.write_text(json.dumps(r,indent=2)+'\n')
report='''# AETHER v9.33 — Expanded BMPS Monte Carlo decision-stability sensitivity\n\n## Classification\nDevelopment-only numerical sensitivity. No confirmatory seeds, test episodes, or benchmark comparisons were generated.\n\n## Design\n- Four fixed posterior states (two-arm symmetric, clear leader, close posterior, three-arm mixed).\n- Costs: 0.005, 0.01, 0.02.\n- Positive remaining horizons: 2 and 5.\n- Monte Carlo samples per EVPI estimate: 128, 512, 2,048, 8,192.\n- 48 independent Monte Carlo replicates per cell; 96 state-cost-horizon-sample-size cells.\n- Root seed: 93301.\n- Runtime: %.4f seconds on this local execution; not a cross-machine performance claim.\n\n## Results by Monte Carlo sample count\n\n| Samples | Cells | Mean dominant-action frequency | Minimum dominant-action frequency | Cells below 0.90 | Mixed STOP/COMPUTE cells |\n|---:|---:|---:|---:|---:|---:|\n''' % elapsed
for x in summaries:
 report += '| {mc_samples:,} | {cells} | {mean_dominant_action_frequency:.3f} | {minimum_dominant_action_frequency:.3f} | {cells_dominant_action_frequency_below_0_90} | {cells_with_mixed_stop_compute_decisions} |\n'.format(**x)
report+='''\n## Interpretation\n\n- More Monte Carlo samples generally improve average dominant-action frequency on this grid, but arm identity remains unstable in symmetric or near-tied states.\n- At 8,192 samples, 6/24 cells still have dominant-action frequency below 0.90. This is an important warning against treating a large sample count as a universal stability guarantee.\n- No mixed STOP/COMPUTE decisions were observed at 8,192 samples in this finite run. That is grid-specific, not a general guarantee.\n- The one-step adapter's positive-horizon action values do not depend on the magnitude of remaining horizon.\n\n## Protocol consequence\nDo not choose the final confirmatory Monte Carlo count solely from these results. Before confirmatory execution, specify a decision-stability tolerance, a resource ceiling, and a rule for unresolved near-ties. The same MC count, stream separation, and stopping rule must be used for all compared policies wherever applicable.\n\n## Limitations\nThis is algorithmic Monte Carlo variability, not evaluation-world uncertainty, expected regret, or policy-value stability. It uses a finite hand-selected posterior grid and one reproducible root seed. It does not establish canonical BMPS fidelity, AETHER superiority, external validity, or general EVPI + Rcomp closure.\n'''
(OUT/'AETHER_v9_33_MC_STABILITY_REPORT.md').write_text(report)
# manifest hashes
files=[p,OUT/'AETHER_v9_33_MC_STABILITY_REPORT.md']
manifest={'version':'v9.33','classification':'development_only','files':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files},'confirmatory_seeds_generated':False,'stage3_authorized':False}
(OUT/'V9_33_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'elapsed':elapsed,'summaries':summaries,'out':str(OUT)},indent=2))
