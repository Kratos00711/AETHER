# AETHER v6.48 — Incremental predictive-value audit

**Status:** completed secondary grouped-CV reanalysis of verified v6.44 development checkpoints. No new search runs or seeds.

## Main result

Five-fold grouped-by-world cross-validation compared a baseline OLS model (tree-node count, sampling time, visited-state coverage) against the same model plus leave-one-run-out peer disagreement. Outcome was oracle visited-state action mismatch. All eight runs from a world were kept in one fold.

Adding peer disagreement reduced held-out RMSE in all 12 depth × reward × exploration cells. Paired 2,000-draw world-cluster percentile intervals for RMSE improvement were above zero in all 12 cells. Mean relative RMSE reduction was 38.12% across correlated-Gaussian cells and 8.65% across Uniform cells.

## Interpretation and limits

This supports incremental predictive information within this finite benchmark and the v6.44 dataset. It is not an independent replication, causal result, intervention benefit, or proof of generalization. The oracle uses privileged latent means; both predictor and outcome derive from policy maps; action-value gaps were not consistently logged and were not imputed. Twelve cell-wise intervals are exploratory and unadjusted. OLS is the only model evaluated.

## Validation

- 1,152/1,152 v6.44 checkpoint hashes verified by the reconstruction pipeline.
- 36,864 candidate records and policy maps reconstructed; 9,216 run-level records.
- v6.47 Bellman identity repeated; max error recorded in raw JSON.
- All held-out predictions are out-of-world under deterministic 5-fold grouping.
- New v6.48 tests: 3 passed.
- Full integrated suite: **NOT VERIFIED**.

## Gate status

No gate promoted. G0 external review outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen. No confirmatory seed manifest.

## Next

Obtain independent statistical review and design a fresh-seed preregistered replication. Do not claim causality or deployment utility without an intervention and deployment-available diagnostic.
