# AETHER v6.46 — Internal metric and inference review

**Status:** completed internal reproducibility and estimand-sensitivity audit of v6.44/v6.45 development evidence. Not an external independent review, independent replication, or confirmatory study.

## What changed
- Verified all 1,152 v6.44 checkpoint hashes and reconstructed 36,864 policy maps and 9,216 run-level records.
- Recomputed the v6.44 leave-one-run-out common-visited disagreement metric exactly; maximum absolute reconstruction error was 0.0.
- Added a stricter all-eight-runs common-state-support disagreement estimand and 1,000-draw world-cluster bootstrap intervals in all 12 cells.
- Strict-support coefficients were positive in all 12 cells; all exploratory intervals excluded zero. Maximum absolute coefficient change versus the original metric was 0.0002763.
- Clarified v6.45 multiplicity method terminology: it uses a max standardized bootstrap deviation with fixed bootstrap-SD studentization, not a fully re-studentized bootstrap-t procedure. Historical v6.45 numerical results remain unchanged.

## Interpretation
The v6.44 association is not materially explained by pair-specific visited-state support in this benchmark. However, the disagreement score is a peer-relative policy outlier measure, not temporal instability within a run, posterior uncertainty, or a causal mechanism. Regret and disagreement share the same policy maps, so shared policy geometry remains a possible explanation. External human statistical review remains outstanding.

## Validation
- v6.46 tests: 3 passed.
- Combined v6.41/v6.44/v6.45/v6.46 targeted tests: 12 passed.
- Python compilation: passed.
- v6.44 checkpoint hashes: 1,152/1,152 verified.
- Reconstructed original metric: exact (max absolute error 0.0).
- Full integrated test suite: **NOT VERIFIED**.

## Gate status
No gate promoted. G0 external mathematical/statistical review outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen. No confirmatory seed manifest generated.

## Next
Obtain external human statistical review, then preregister a confirmatory design with an independently defined decision-quality outcome, a predeclared multiplicity procedure, and a fresh seed family. Do not tune on v6.44–v6.46.
