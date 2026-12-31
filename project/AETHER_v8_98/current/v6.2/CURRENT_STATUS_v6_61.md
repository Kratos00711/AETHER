# AETHER v6.61 — Current Status

**Increment:** VOC rollout likelihood and adaptive-sequence audit  
**Date:** 3 December 2026

## Deliverables
- `src/aether_v6/rollout_sequence_diagnostics_v661.py`: ordered-sequence autocorrelation, HAC sensitivity, batch-means, split-half drift and Q* deviation diagnostics.
- `tests/test_rollout_sequence_diagnostics_v661.py`: synthetic AR(1), constant-sequence and validation tests.
- `docs/review/AETHER_v6_61_VOC_Rollout_Calibration_Audit.md`: reanalysis of retained v6.26 summaries and statistical estimand audit.
- `STATE_v6_61_CONTINUATION.md`: continuation and freeze constraints.
- Clarified `RolloutCalibration` API documentation and added explicit `deviation_from_q_star` / descriptive-only alias properties without breaking legacy fields.

## Evidence reanalysis
- Existing v6.26 calibration has 8 independent sampler-seed replicates × 2,000 ordered returns, but only replicate summaries are retained.
- Mean replicate return: 0.4589701914; exact Q*: 0.4651710271; mean deviation: -0.0062008357.
- Between-seed SD of replicate means: 0.0032394984; SE across 8 sampler seeds: 0.0011453357.
- Seven of eight replicate means are below Q*. Mean within-replicate sample variance is 0.0573648426 versus terminal arm observation-noise variance 0.0025.
- The deviation from Q* conflates finite-search/continuation-policy approximation and Monte Carlo error. It is not identified pure Monte Carlo bias. Existing summary JSON cannot support retrospective autocorrelation/HAC/batch-means/drift calculations.

## Validation
- New diagnostic and relevant VOC regressions: 35 passed in 10.90 seconds.
- Existing v6.26 ordered samples are unavailable; no new rollout sequences generated.
- Python compilation passed for the changed implementation and tests. Full integrated test suite remains NOT RUN / NOT VERIFIED.

## Gate state — unchanged
G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.

No new environments, worlds, UCT searches, evaluation episodes, policy tuning, seeds, data collection or confirmatory runs. No exploration coefficient changed. No gate promoted.
