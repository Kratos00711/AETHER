# AETHER v7.58 — Current Status

**Active branch:** `current/v6.2`  
**Parent:** v7.53  
**Checkpoint:** v7.58  
**Date:** 2026-12-05

## Completed v7.54–v7.58

1. Added source-anchored comparator reference registry with explicit distinctions between mathematical model validation, implementation checks and full empirical paper reproduction.
2. Added an independent exact Bellman reference for the Callaway et al. (2018) Bernoulli metalevel probability model; checked production exact DP at small horizons and a two-arm 25-total-action case.
3. Added IDS two-arm Beta(1,1) analytic reference checks and a separate independent-normal KG closed-form equation check. The production KG remains Beta-Bernoulli and is not conflated with Gaussian KG.
4. Expanded BAMCP exact-oracle checks to three tiny Arena cases. Dynamic VOC remains a model-specific Gaussian-tree quadrature validation; no generic canonical Dynamic VOC reproduction is claimed.
5. Created a source-hash-bound external review handoff. No external reviewer has been obtained; status remains PENDING_NOT_OBTAINED.

## Validation

`diagnostics/TEST_VALIDATION_v7_58.md`: 14 new canonical-reference tests passed; 57 directly relevant tests passed across isolated modules; 790 tests collected with zero collection errors after repairing `pytest.ini`. A single uninterrupted full-suite pass is not claimed.

## G4 and scientific status

G4 remains OPEN / NOT PASSED. All comparator families remain development-only. No confirmatory experiment, new confirmatory seed, tuning campaign or gate promotion was performed. Track B v4 remains frozen; Track A negative results and P0–P11 historical evidence remain preserved. Paper drafting remains deferred.

See `diagnostics/CANONICAL_REFERENCE_AUDIT_v758.json` and `docs/AETHER_v7_54_to_v7_58_Canonical_Reference_Expansion.md`.
