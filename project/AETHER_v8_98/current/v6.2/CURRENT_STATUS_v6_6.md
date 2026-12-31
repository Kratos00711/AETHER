# AETHER v6.6 — Current Status

**Updated:** 2026-12-01  
**Active development line:** v6.6  
**Historical sources:** P0–P11, Track A and prior Track B releases remain preserved and read-only.

## Software validation
- Full test suite: **92 passed**.
- V-IDS variance-information calculation corrected and independently reconstructed in regression tests.
- KG one-step Beta-Bernoulli value checked against exhaustive predictive outcome enumeration.
- Python compilation passed.
- A non-fatal spreadsheet-runtime warmup warning appears in the environment's Python startup; it did not affect compilation or test execution.

## v6.6 source-level baseline findings

### V-IDS
A real implementation bug was found: the prior conditional-mean numerator summed both reward outcomes, making it equal to the probability of the conditioning optimal-arm event. This produced a conditional mean of one rather than E[Y_a | A*=j]. The implementation now uses the joint success probability divided by P(A*=j), and computes Var(E[Y_a | A*]) as specified by Russo & Van Roy.

### IDS / V-IDS Monte Carlo
Four fixed Beta-Bernoulli posterior states were tested against 500,000-draw references, with five repeated runs at 5k, 10k, 25k and 50k posterior samples. Feature RMSE generally decreased with sample count. Symmetric states can have non-unique optimal mixtures, so mixture L1 distance is not a reliable convergence criterion; achieved reference objective is used instead. This is a narrow numerical diagnostic, not a universal convergence guarantee.

### KG
The one-step KG calculation matches exact enumeration of the Bernoulli predictive outcomes for each action and is permutation invariant in tests. Scope remains one-step independent Beta-Bernoulli KG, not general multi-step KG.

See:
- `docs/IDS_VIDS_Fidelity_Audit_v6_6.md`
- `experiments/ids_vids_mc_convergence.py`
- `results/dev/ids_vids_mc_convergence_v6_6.json`

## Scientific gates
- **G0:** independent human mathematical review outstanding.
- **G1:** not passed; BAMCP has not demonstrated reliable superiority to the strong shallow planner.
- **G2:** open; finite-world interval work is not yet sequential posterior-state calibration.
- **G3:** open; shared allocator headroom/fairness stress tests remain.
- **G4:** open; V-IDS bug repaired and selected IDS/V-IDS/KG numerical checks pass, but full canonical fidelity, broad posterior grids, policy-level comparisons and tuning parity remain.
- **G5:** open; fully matched integrated comparisons remain.
- **G6:** not frozen; no confirmatory seeds generated.

## Next work
1. Expand IDS/V-IDS validation to an independent exact/numerical reference grid and test ties and posterior concentration.
2. Audit KG against the exact definition and reference examples in its selected canonical paper, including whether the sequential benchmark needs multi-step KG rather than one-step KG.
3. Complete BMPS paper-scale k=2..5 protocol and tuning/validation/test separation.
4. Complete Static/Dynamic VOC reference validation and nested-MC calibration.
5. Run allocator stress tests and integrated matched-budget comparisons only after component baselines are stable.
6. Do not generate confirmatory seeds until G0–G5 are cleared.

## Reproduction
From this directory:
```bash
./run_tests.sh
```
