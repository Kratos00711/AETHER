# AETHER v7.43 — Current Status

**Active branch:** `current/v6.2`  
**Parent:** v7.38  
**Checkpoint:** v7.43  
**Date:** 2026-12-05

## Completed v7.39–v7.43

1. Added versioned phase-trace archive export/validation, digest verification, run/method/pipeline identity checks, and aggregation-boundary validation.
2. Added instrumentation overhead and monotonic-clock diagnostics with alternating measurement order. Results are diagnostic only; no runtime subtraction is allowed.
3. Added bounded source-to-code comparator fidelity registry for BMPS, Dynamic VOC, IDS, V-IDS, KG, and BAMCP, including supported claims and blocked claims.
4. Added explicit objective matching, native-work preservation, calibrated conversion-model contract, and separate wall-clock comparison rules.
5. Added reproducibility-package readiness audit. It correctly reports that the draft preregistration is not frozen and that confirmatory seeds, current release hash binding, and independent review remain outstanding.

## Focused validation

- Five new test modules: 12 tests passed. Full partitioned coverage: 742 passed (633 ordinary + 108 process/spawn-sensitive + 1 preserved publication audit), 0 failed, 0 skipped; one existing sklearn warning. See `diagnostics/TEST_VALIDATION_v7_43.md`.
- No scientific or confirmatory experiment was run.
- G0–G6 unchanged; no gate promotion.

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

## Comparator fidelity summary

- BMPS: restricted task implementation; explicit BO/protocol variants remain.
- Dynamic VOC: restricted Gaussian-tree variant, not a general metareasoning planner.
- IDS: Bayesian IDS structure, Monte Carlo posterior integration, independent Beta-Bernoulli scope.
- V-IDS: variance-information proxy, distinct from mutual-information IDS.
- KG: exact one-step Beta-Bernoulli KG, not multi-step optimal planning.
- BAMCP: root-sampled BA-UCT core with fixed rollout and restricted environments; no full paper-feature parity claim.

These classifications do not close G4. Canonical toy-problem validation, independent review, and matched objective/budget evidence are still required.

## Preservation and release constraints

Track B v4 remains frozen. Track A negative findings and P0–P11 historical evidence remain immutable. No confirmatory seeds, tuning campaigns, gate promotions, or paper drafting were performed.
