# AETHER v7.48 — Current Status

**Active branch:** `current/v6.2`  
**Parent:** v7.43  
**Checkpoint:** v7.48  
**Date:** 2026-12-05

## Completed v7.44–v7.48

1. Added independent tiny references for one-step Beta-Bernoulli KG, IDS statistics, exact BMPS metalevel DP, and static two-leaf Gaussian VOC; BAMCP has structural invariants only.
2. Added fixed property grids for KG, IDS and BMPS.
3. Added local native-counter timing calibration for BMPS posterior arm draws, VOC leaf computations, BAMCP root simulations and exact-DP memoized states.
4. Added a source-hash-bound adversarial review report. External independent review was not obtained.
5. Added strict calibration loading and budget-contract integration. Fixed missing workload-fingerprint equality enforcement in budget comparisons.

## Validation

- 766 tests collected.
- 28 focused tests passed, including the directly affected budget contract tests.
- Compilation passed; 252 Python files AST-parse; 1,302 JSON files parse.
- Broad ordinary-suite execution timed out at approximately 56%; full 766-test partitioned coverage is not claimed.
- Local timing evidence is hardware/workload-specific and diagnostic only.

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

## Preservation constraints

Track B v4 remains frozen. Track A negative findings and P0–P11 historical evidence remain unchanged. No confirmatory seeds, tuning campaigns, gate promotions, or paper drafting were performed.
