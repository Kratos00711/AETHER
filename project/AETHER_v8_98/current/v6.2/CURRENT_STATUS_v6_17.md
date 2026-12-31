# AETHER v6.17 — current status

- Added `src/aether_v6/voc_reference.py`: independent deterministic adaptive-quadrature reference for one-step Static/Dynamic VOC in AETHER's restricted independent-Gaussian deterministic root-group tree.
- Dynamic reference evaluates each Gaussian-group expected maximum through a CDF-product integral, and integrates over the posterior-mean innovation with adaptive outer quadrature split at the max-operation crossing.
- Added five targeted tests: two-identical-normal closed form, outer tolerance stability, Static VOC vs large-sample MC, Dynamic VOC vs independent-replicate nested MC, and invalid-input rejection.
- VOC targeted suite: **15 passed in 11.81s**.
- Outer tolerance stability on the recorded case: 40/80/160/320 settings agree to <2.3e-13.
- Three development MC cross-checks (8 independent replicates x 6,000 samples) are in `results/dev/voc_quadrature_crosscheck_v6_17.json`. One near-zero case has a negative MC mean; discrepancy is 1.29 replicate SE, and is preserved without clipping.
- This validates only a restricted independent-Gaussian deterministic-tree special case. Full Sezener & Dayan MCTS/search-graph fidelity, correlated priors, stochastic transitions, canonical examples, stopping-policy parity, tuning parity and wall-clock parity remain outstanding.
- Full integrated test suite was not run to completion in this increment; status remains NOT VERIFIED. Targeted VOC suite is verified.
- G0 awaiting independent mathematical review; G1 not passed; G2–G5 open/incomplete; G6 not frozen. G4 remains OPEN / NOT PASSED. No confirmatory seeds generated.
- Resume from this file, `docs/Static_Dynamic_VOC_Quadrature_Audit_v6_17.md`, `STATE.md`, `Master_Plan_v6.md`, and `governance/GATE_LEDGER.md`.
