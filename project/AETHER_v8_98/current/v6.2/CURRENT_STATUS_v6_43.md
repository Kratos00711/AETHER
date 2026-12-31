# AETHER v6.43 — release reconciliation and precision plan

**Status:** completed as a release-integrity audit and pilot-based design analysis. No new UCT search experiment was run.

1. Recovered the v6.41 workspace as the last verified complete checkpoint; v6.39–v6.41 source, reports and raw results are present.
2. Audited the supplied v6.42 ZIP. It is stale: latest internal status is v6.38, and it lacks v6.39–v6.42 increment artifacts. The prior conversational v6.42 outcome is UNVERIFIED and excluded from evidence.
3. Built a deterministic cluster-resampling precision projection from actual v6.41 run-level raw data (48 worlds × 8 runs per cell), preserving world clusters.
4. At 3,000 bootstrap draws per condition/target, 96 worlds per depth × reward-model stratum is the smallest tested design with maximum projected 95% correlation-interval half-width ≤0.07 across all 12 cells.
5. Proposed next independent development design: 384 unique worlds total; eight search runs per world per each of three frozen exploration coefficients; 9,216 UCT runs; 36,864 candidate records.

This is a pilot-based precision projection, not formal power, a guarantee, a confirmatory design, or evidence of causality/superiority. It assumes v6.41 pilot clusters are representative. No coefficient changed and no confirmatory seeds were generated.

## Validation

- v6.43 precision-plan tests plus v6.38/v6.35/v6.41 targeted tests: 11 passed.
- Python compileall: passed.
- Full integrated test suite: NOT VERIFIED.
- G0 review outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen.
