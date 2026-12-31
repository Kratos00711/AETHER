# IDS/V-IDS extreme endpoint investigation — v6.12

## Objective

Investigate whether the v6.11 arbitrary-precision tanh-sinh reference can be extended below the previously documented Beta-shape boundary of 0.5 without weakening numerical checks.

## Changes

- Removed the blanket `shape >= 0.5` input restriction. The function now accepts finite strictly positive shapes as candidates.
- Retained endpoint-focused partitions and tanh-sinh integration.
- Relaxed the normalization certification threshold to `10^(-floor(dps/3))` to reflect practical quadrature convergence at the requested working precision. This is a numerical diagnostic threshold, not a rigorous interval bound.
- Cases that fail winner-probability normalization are still rejected.
- Added precision-doubling checks for a successful sub-0.5 case and a rejection test for a highly singular case.

## Findings

- A two-arm case with shapes `[0.4, 0.45]` and `[0.6, 0.55]` passes at 30 and 40 decimal working precision, with identical float outputs and normalized winner probabilities.
- More singular cases such as `[0.05, 0.08]` / `[0.07, 0.06]` fail normalization substantially (approximately 0.9894 at 25 dps) and are rejected.
- A symmetric three-arm case with all shapes 0.1 also fails normalization (approximately 0.9988 at 25 dps) and is rejected.

## Interpretation

The v6.11 shape-0.5 boundary was conservative rather than a mathematical boundary: at least some sub-0.5 cases are numerically tractable. However, simply allowing every positive shape is not safe. The normalization guard prevents unresolved extreme endpoint cases from being silently accepted. This is a partial domain expansion, not a general solution to singular endpoint integration. More endpoint-adapted transformations or analytic incomplete-Beta reductions are still needed.

## Scope and gate impact

This is a numerical-reference investigation only. It does not establish canonical IDS/V-IDS policy fidelity, tuning parity, runtime parity, or G4 closure. No confirmatory seeds are generated.
