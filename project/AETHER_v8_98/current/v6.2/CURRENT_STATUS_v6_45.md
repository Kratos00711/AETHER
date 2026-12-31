# AETHER v6.45 — Coverage sensitivity and multiplicity audit

**Status:** completed secondary analysis; not an independent replication or confirmatory study.

## What changed
- Reopened and verified the v6.44 aggregate source: 9,216 run-level records, 12 cells, 96 worlds × 8 runs per cell.
- Added coverage-adjusted within-world regressions, wall-time omission sensitivity, and coverage-only sensitivity.
- Added paired-world cluster bootstrap max-|t| simultaneous inference across the 12 primary disagreement coefficients (2,000 draws).
- No new UCT runs, no new seeds, no tuning, no historical overwrite.

## Findings
- Coverage varied within worlds in only 7/12 cells and was omitted explicitly where it had no within-world variation.
- Where estimable, coverage adjustment changed coefficients only slightly; largest absolute change ≈0.000271.
- Max-|t| critical value: 2.8746. All 12 family-wise simultaneous 95% intervals exclude zero.
- All maxT-adjusted p-values are at Monte-Carlo resolution floor ≤1/2001≈0.00050; do not report as exact zero.
- The association remains observational and derived from the same v6.44 data. It is not causal evidence.

## Validation
- New v6.45 tests: 3 passed.
- Python compilation: passed.
- Full integrated test suite: **NOT VERIFIED**.

## Gate status
No gate promoted. G0 independent mathematical review outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen. No confirmatory seed manifest generated.

## Next
Seek independent mathematical/statistical review of the disagreement estimand and maxT procedure. Then pre-register a new confirmatory experiment with a separate seed family, fixed estimands, a declared multiplicity family, and coverage-aware policy comparisons. Do not tune parameters on v6.44/v6.45.
