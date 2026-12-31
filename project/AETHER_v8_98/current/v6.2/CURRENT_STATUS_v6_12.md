# AETHER v6.12 — current status

- Investigated extension of the independent mpmath tanh-sinh IDS/V-IDS reference below Beta shape 0.5.
- Removed blanket >=0.5 restriction; finite strictly positive shapes are now attempted, with normalization validation retained.
- Sub-0.5 case `[0.4, 0.45] / [0.6, 0.55]` passed precision-doubling at 30/40 dps; outputs agreed at float precision and pstar normalized.
- Highly singular case `[0.05, 0.08] / [0.07, 0.06]` failed normalization (about 0.9894 at 25 dps) and is explicitly rejected. Symmetric three-arm shape-0.1 case also failed normalization (about 0.9988) and is rejected.
- New high-precision test file: 8 passed in 27.96s.
- Full suite currently NOT VERIFIED: execution exceeded the available time budget while running pre-existing long-running IDS quadrature/optimizer stress tests. Do not carry forward the v6.11 118-pass claim as the v6.12 suite result. Re-run with a longer budget or profile the slow tests.
- No confirmatory seeds generated; G4 remains open; all historical evidence preserved.
- Resume from this file, then `STATE.md`, `governance/GATE_LEDGER.md`, and `governance/NEXT_V6_EXECUTION_LOG.md`.
