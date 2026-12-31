# AETHER v6.3 — Numerical Input Validation Addendum

**Date:** 2026-12-01  
**Branch:** Current v6 development  
**Scope:** Defensive validation only; no benchmark, acceptance threshold, seed, or historical result changed.

## Change

The regret decomposition previously rejected negative regret components but did not reject NaN or infinite oracle/policy values. Since comparisons with NaN are false, malformed numerical inputs could pass the component checks and contaminate downstream reporting.

`src/aether_v6/decomposition.py` now:
- rejects non-finite perfect-information and Bayes-adaptive values;
- converts policy values to a numeric sequence and rejects empty/non-finite inputs;
- uses `math.fsum` for averaging the evaluated policy values;
- rejects non-finite or negative reference-error bounds;
- accepts NumPy sequences without ambiguous truth-value checks.

## Regression coverage

Added `tests/test_decomposition_validation_v63.py` covering:
- NumPy policy-value arrays;
- empty, NaN and infinite policy values;
- NaN/infinite oracle values;
- negative/non-finite reference-error bounds;
- finite reference-error calculations.

## Validation

- Full v6.3 test suite: **69 passed**.
- Command: `PYTHONPATH=src python -m pytest -q`
- Runtime in this execution: 24.07 seconds.
- No confirmatory experiment was run.
- No preregistration was frozen.
- No G0–G6 scientific gate was promoted by this software repair.

## Interpretation

This is a correctness hardening change, not evidence of algorithmic superiority or estimator calibration. G0, G1, G2, G3, G4, G5 and G6 retain their prior status until their specified evidence requirements are met.
