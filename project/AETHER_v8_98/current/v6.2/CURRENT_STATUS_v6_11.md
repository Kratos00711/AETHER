# AETHER v6.11 — current status

- Independent mpmath arbitrary-precision tanh-sinh reference added for IDS/V-IDS Beta posterior statistics.
- Explicit supported domain: 2–5 arms, all Beta shapes >= 0.5; unsupported inputs rejected.
- Four independent SciPy-vs-mpmath cases agree to maximum absolute errors between 1e-13 and 1e-16 depending on statistic.
- Full suite: **118 passed**; compileall passed.
- Does not solve the highly singular <0.5 endpoint cases and does not close G4.
- G0 review outstanding; G1 not passed; G2/G3/G4/G5 open; G6 not frozen. No confirmatory seeds generated.
- Resume from this file, then `STATE.md`, `governance/GATE_LEDGER.md`, and `governance/NEXT_V6_EXECUTION_LOG.md`.
