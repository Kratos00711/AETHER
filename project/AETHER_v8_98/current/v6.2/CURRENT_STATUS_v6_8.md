# AETHER current status — v6.8 (2026-12-01)

## Latest completed development increment

**IDS/V-IDS posterior statistics independently checked against Beta-integral quadrature.**

- Added independent adaptive-quadrature reference for Beta-Bernoulli `pstar`, expected regret, mutual information and variance-information statistics.
- Added symmetric Uniform posterior closed-form checks for 2–5 arms.
- Added Monte Carlo comparison tests over skewed, concentrated, near-tie and dominant-arm states.
- Added an 8-state, 500,000-draw diagnostic JSON.
- Observed max absolute discrepancies: delta 0.0004481; mutual information 0.0007613; variance-information 0.0003472; pstar 0.0012913.
- Full package test suite: **110 passed**.

This is a finite-grid numerical calibration result, not a universal error guarantee. G4 remains OPEN; full canonical baseline fidelity and tuning parity are not complete.

## Gate ledger snapshot

- G0: independent human mathematical specification review outstanding.
- G1: NOT PASSED; corrected BAMCP pilot did not reliably beat depth-2 expectimax.
- G2: OPEN; finite-world estimator/interval work does not yet establish full sequential posterior-state calibration.
- G3: OPEN; allocator headroom/fairness stress tests incomplete.
- G4: OPEN; IDS/V-IDS numerical component validations advanced, but canonical policy fidelity, tuning parity and matched comparisons remain incomplete.
- G5: OPEN; integrated matched comparisons/runtime/power incomplete.
- G6: NOT FROZEN; no confirmatory seed manifest.

No confirmatory seed generation until G0–G5 are cleared and preregistration is frozen.

## Next recommended increment

Stress-test the quadrature reference and MC estimator over extreme Beta shapes and increasing arm counts; independently vary quadrature tolerances and MC sample sizes. Then continue canonical baseline audit and matched-budget design. Preserve all historical evidence and keep v6 as the active development line.
