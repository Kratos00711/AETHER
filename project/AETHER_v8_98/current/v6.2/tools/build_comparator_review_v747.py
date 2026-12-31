#!/usr/bin/env python3
"""Build source-bound, adversarial comparator review evidence (v7.47)."""
from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FILES=[
 'src/aether_v6/bandit_baselines.py','src/aether_v6/ids_quadrature.py',
 'src/aether_v6/bmps.py','src/aether_v6/voc.py','src/aether_v6/voc_reference.py',
 'src/aether_v6/bamcp.py','src/aether_v6/arena.py',
 'src/aether_v6/comparator_toy_validation_v744.py',
 'tests/test_comparator_toy_validation_v744.py',
 'tests/test_comparator_property_checks_v745.py']
FINDINGS=[
 {'method':'KG','toy_validation':'exact one-step predictive enumeration matches independent formula to floating-point tolerance',
  'scope':'independent Beta-Bernoulli arms; one observation; terminal best posterior mean',
  'residual':'does not validate correlated-normal KG or multi-step finite-horizon optimality'},
 {'method':'IDS','toy_validation':'deterministic logit-line quadrature agrees with independently seeded Monte Carlo statistics on two-arm toy states; normalization and nonnegative information checks across a small parameter grid',
  'scope':'independent Beta-Bernoulli arms; posterior expected-regret and mutual-information statistics',
  'residual':'MC estimator uncertainty and high-dimensional scaling remain; not a general Bayesian model validation'},
 {'method':'BMPS exact metalevel DP','toy_validation':'production DP value agrees with separate brute-force Bellman recursion on a small two-arm state and parameter grid',
  'scope':'independent Beta-Bernoulli arms; finite computation horizon; terminal best posterior mean minus per-computation cost',
  'residual':'does not validate the learned feature-linear BMPS policy or paper-wide domain generality'},
 {'method':'Dynamic VOC','toy_validation':'Gaussian expected-maximum identity and static two-leaf VOC agree with independent quadrature reference',
  'scope':'independent Gaussian leaves; one noisy computation; static two-leaf root',
  'residual':'nested dynamic VOC remains a restricted Gaussian-tree estimator; no general computation graph validation'},
 {'method':'BAMCP','toy_validation':'root visit count equals requested simulation budget; tree expands; depth respects finite horizon',
  'scope':'finite Beta-Bernoulli Arena; static latent parameter; root-sampled model per simulation',
  'residual':'structural invariant tests are not an independent exact planner oracle or full BAMCP reproduction'}]

def main():
    sources=[]
    for rel in FILES:
        p=ROOT/rel
        if not p.is_file(): raise SystemExit(f'missing review source: {rel}')
        raw=p.read_bytes(); sources.append({'path':rel,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
    out={'schema':'aether.comparator-adversarial-review.v1','review_id':'v7.47',
      'review_type':'independent mathematical toy references plus adversarial internal source-to-code second pass',
      'external_reviewer':'not obtained; no claim of external independent review',
      'confirmatory_data_used':False,'confirmatory_experiments_run':False,
      'source_files':sources,'findings':FINDINGS,
      'overall':'restricted toy validation supports selected mathematical components; does not establish universal canonical fidelity or comparator parity',
      'g4_implication':'G4 remains OPEN / NOT PASSED; toy validation is necessary but insufficient for canonical baseline eligibility'}
    p=ROOT/'diagnostics'/'COMPARATOR_ADVERSARIAL_REVIEW_v747.json'
    p.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print(f'wrote {p} with {len(sources)} source hashes and {len(FINDINGS)} bounded findings')
if __name__=='__main__': main()
