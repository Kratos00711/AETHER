# AETHER current status — v6.9 (2026-12-01)

## Latest completed development increment

**IDS/V-IDS extreme-posterior reference hardening and arm-count scaling.**

- The independent Beta quadrature reference now rejects QUADPACK `IntegrationWarning` and non-finite estimates instead of accepting finite but uncertified outputs.
- Two highly singular small-shape posterior cases are explicitly rejected; concentrated and near-boundary concentrated cases returned without warnings.
- Compared MC IDS statistics against quadrature for 2, 3, 4, 5 and 8 arms, with 3 independent seeds at 20k, 100k and 200k draws per state.
- Maximum observed discrepancies over this development grid: delta 0.0049944; mutual information 0.0021083; variance information 0.0009970; pstar 0.0070459. These include 20k-draw runs and are not confidence bounds.
- Added eight-arm comparison and unresolved-quadrature rejection tests.
- Full package suite plus compile check: **112 passed**.

The reference is now safer but not yet robust for all Beta shapes below one. Rejection of difficult cases is a limitation explicitly retained in the report, not a validation pass.

## Gate ledger snapshot

- G0: independent human mathematical specification review outstanding.
- G1: NOT PASSED; corrected BAMCP pilot did not reliably beat depth-2 expectimax.
- G2: OPEN; finite-world estimator/interval work does not yet establish full sequential posterior-state calibration.
- G3: OPEN; allocator headroom/fairness stress tests incomplete.
- G4: OPEN; IDS/V-IDS components have improved numerical checks, but canonical policy fidelity, tuning parity and matched comparisons remain incomplete.
- G5: OPEN; integrated matched comparisons/runtime/power incomplete.
- G6: NOT FROZEN; no confirmatory seed manifest.

No confirmatory seed generation until G0–G5 are cleared and preregistration is frozen.

## Next recommended increment

Build an endpoint-robust independent quadrature reference for Beta shapes below one and cross-check it against high-precision integration. Preserve strict failure behavior; do not loosen tolerances simply to obtain a result.
