# AETHER v6.44 — checkpointed independent UCT replication

**Status:** completed development replication; not confirmatory.

## Design and execution
- 96 independent latent worlds per depth × reward-model stratum; 384 unique worlds total.
- Depths 3/4; correlated Gaussian and uncorrelated Uniform reward models.
- Frozen exploration grid `{0.5, sqrt(2), 2.0}`; no tuning.
- 8 independent search replicates per world/coefficient; 4 candidate leaves per replicate.
- 1,152 checkpoint units; 36,864 candidate-level UCT searches/records; 36,864 policy maps; 9,216 replicate bundles.
- Fresh v6.44 seed namespace with 36,864-entry explicit seed ledger.
- Checkpointing is atomic, idempotent, SHA-256 validated, and resumable. One interrupted orchestration was recovered by registering an already committed orphan unit and completing the remaining units; final manifest has 1,152/1,152 verified units.

## Main result
For each of 12 depth × reward-model × exploration cells, run-level regret and leave-one-run-out common-visited policy disagreement were demeaned within world. Standardized multiple regression controlled for within-world mean tree-node count and sampling wall-clock time. All 12 disagreement coefficients were positive and all 12 exploratory 95% world-cluster bootstrap intervals (2,000 draws) excluded zero. Magnitudes differ by model/depth. Full table and methods are in `current/v6.2/docs/UCT_Effort_Adjusted_Independent_Replication_v6_44.md`; raw run-level JSON is `current/v6.2/results/dev/uct_effort_adjusted_replication_v6_44.json`.

This is observational development evidence, not causal or confirmatory evidence. Tree-simulation count has no within-world replicate variation; visitation coverage is near-ceiling and not a stable common covariate in all cells, so both are reported descriptively rather than claimed as universally controlled. No exploration coefficient was selected or changed.

## Validation
- 1,152/1,152 checkpoint units verified; 36,864 candidate records and policy maps; 9,216 run-level records.
- 36,864 unique seeds recorded in `current/v6.2/results/dev/uct_v6_44_seed_ledger.json`.
- Targeted regression tests: 49 passed.
- Python compilation: passed.
- Full integrated test suite: **NOT VERIFIED**.

## Gate status
No gate promoted. G0 independent mathematical review outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen. No confirmatory seed manifest generated. Historical evidence and prior archives remain preserved. Active development line remains v6.

## Next
Predeclare a confirmatory design only after independent G0–G5 review and baseline-fidelity closure. For development, perform sensitivity analysis for coverage adjustment and multiplicity-aware inference; do not tune the exploration grid using v6.44 results.
