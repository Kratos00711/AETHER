# AETHER integrated workspace — current handoff (v6.10)

Active development line: `current/v6.2/` (directory name retained from the original package path; current increment is v6.10). Historical P0–P11, Track A, Track B release, G1–G4 implementation history and earlier v6 packages are preserved.

Latest increment: logit-transformed adaptive quadrature for IDS/V-IDS Beta posterior statistics. See `current/v6.2/CURRENT_STATUS_v6_10.md` and `current/v6.2/docs/IDS_VIDS_Endpoint_Robust_Quadrature_v6_10.md`.

Tests: 112 passed; compileall passed. Several sub-unit Beta shape cases now integrate successfully, but very singular multi-arm and near-zero-shape cases still fail strict QUADPACK error certification and are rejected. No claim of universal endpoint robustness is made.

G0–G6 remain open/not frozen as recorded in `governance/GATE_LEDGER.md`; no confirmatory seeds generated. G4 remains open. Next: independent arbitrary-precision cross-validation and supported-domain characterization.

For continuation, start with this file, then `current/v6.2/CURRENT_STATUS_v6_10.md`, `current/v6.2/STATE.md`, `governance/GATE_LEDGER.md`, and `governance/NEXT_V6_EXECUTION_LOG.md`.
