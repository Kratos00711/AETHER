# AETHER v7.53 — Current Status

**Active branch:** `current/v6.2`  
**Parent:** v7.48  
**Checkpoint:** v7.53  
**Date:** 2026-12-05

## Completed v7.49–v7.53

1. Added independent exact finite-horizon Bayes-adaptive reference recursion for tiny Beta-Bernoulli Arena states; BAMCP selected action and return estimate compared with exact oracle on one fixed tiny case.
2. Added calibration v2 with deterministic bootstrap intervals for median seconds/native-unit, MAD and relative MAD; loader validates uncertainty metadata. Converter still uses point medians.
3. Added matched development-only comparison contract composing objective, budget, workload and protocol checks; confirmatory stage is rejected.
4. Prepared source-hash-bound external review packet. Status remains NOT_REVIEWED; external reviewer not obtained.
5. Added development-only comparator protocol and conservative G4 eligibility report. No benchmark execution.

## Validation

See `diagnostics/TEST_VALIDATION_v7_53.md`. Focused tests and static checks are reported there. Full test-suite coverage is not claimed unless explicitly partitioned and completed.

## Scientific status — unchanged

| Gate | Status |
|---|---|
| G0 | OPEN |
| G1 | NOT PASSED |
| G2 | OPEN / INCOMPLETE |
| G3 | OPEN / NOT DEMONSTRATED |
| G4 | OPEN / NOT PASSED |
| G5 | OPEN / INCOMPLETE |
| G6 | NOT FROZEN |

## Preservation

Track B v4 remains frozen. Track A negative findings and P0–P11 historical evidence remain unchanged. No confirmatory seeds, tuning, gate promotions or paper drafting.
