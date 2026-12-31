# AETHER v6.11 — current handoff

Active development line: `current/v6.2/` (original package path retained). Read `current/v6.2/CURRENT_STATUS_v6_11.md`, then `current/v6.2/STATE.md`, `governance/GATE_LEDGER.md`, and `governance/NEXT_V6_EXECUTION_LOG.md`.

v6.11 adds an independent mpmath arbitrary-precision tanh-sinh reference for IDS/V-IDS Beta posterior statistics. It cross-checks the SciPy logit reference on four cases (2–4 arms, all shapes >= 0.5) with maximum absolute discrepancies: expected regret 1.67e-16, mutual information 5.78e-13, variance information 2.75e-13, and pstar 2.22e-16. Full suite: 118 passed; compileall passed.

The mpmath reference deliberately rejects shapes below 0.5; extremely singular endpoint cases remain unresolved. This is finite-grid numerical validation, not a universal guarantee or G4 closure. G0 review outstanding; G1 not passed; G2–G5 open; G6 not frozen. No confirmatory seeds generated. Historical P0–P11, Track A, Track B and prior v6 evidence remain preserved.
