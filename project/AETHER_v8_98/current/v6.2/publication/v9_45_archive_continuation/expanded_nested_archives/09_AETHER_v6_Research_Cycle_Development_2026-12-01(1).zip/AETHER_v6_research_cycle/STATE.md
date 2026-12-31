# AETHER v6 — Resume State

**Last updated:** 2026-12-01  
**Status:** development cycle active; not preregistered/frozen; no confirmatory run.

## Completed in this session

1. Audited the available v5.2 repair/recheck reports and v5.3.1 corrected validation package. Confirmed the narrow v5.3.1 scope: one-shot four-project benchmark; H4 parent-independent SIGALRM process timeout; no canonical BMPS, Dynamic VOC, IDS or BAMCP suite.
2. Wrote `docs/Regret_Decomposition_v6.md` with a sequential finite-horizon theorem, assumptions, posterior-draw independence, fresh replanning randomness, reference error bounds and CRR edge cases.
3. Wrote `docs/G1_H4_Repair_Protocol.md` and `prereg/prereg_v6_draft.md`.
4. Implemented BMPS (one-parameter and multi-option Beta-Bernoulli metalevel tasks), IDS, V-IDS, KG, Static/Dynamic VOC, independent BAMCP, exact DP candidate, component estimators, AETHER meta-action router, shared marginal allocator and parent-enforced H4 deadline runner.
5. Added 29 unit/property tests; latest run: 29 passed.
6. Ran development-only pilots for Arena-Deep, BMPS, IDS/V-IDS/KG and VOC. Raw results are under `results/dev/`.

## Current gate status

- G0: AI-assisted mathematical specification drafted; independent human expert review outstanding.
- G1: NOT PASSED. BAMCP improves on B1 in current pilots but does not reliably beat depth-2 expectimax.
- G2: partial toy estimator/unit checks only; exact calibration ladder not complete.
- G3: not run in v6.
- G4: partial baseline implementations exist, but fidelity/tuning parity audit incomplete.
- G5: not run for full integrated confirmatory design.
- G6: not frozen. No confirmatory seed manifest generated.

## Integrity

- Historical P0–P11 and Track A/v4/v5 packages are read-only.
- v6 development seed ledger: `results/dev/seed_ledger_v6.json`.
- Roots 30001–30032 were retired after an interrupted high-budget development command.
- No v6 confirmatory roots have been generated or consumed.

## Next steps

1. Review `docs/Baseline_Fidelity_Register.md` and source implementations against exact published equations/pseudocode.
2. Validate BMPS on canonical k=2..5 task with exact DP and sufficient BO budget; report deviations and tune parity.
3. Validate Static/Dynamic VOC against paper's deterministic Gaussian bandit-tree examples and quantify nested-MC error.
4. Validate IDS/V-IDS/KG on canonical Bernoulli tasks with posterior-sample convergence and matched seeds.
5. Extend BAMCP calibration ladder and redesign Arena-Deep until G1 either passes a preregistered development gate or is honestly dropped.
6. Integrate AETHER's compute-vs-information meta-action policy and allocator into the sequential benchmark; run G3/G5.
7. Only after G0–G5 pass: freeze `prereg_v6.md`, configs, source hashes and a new disjoint confirmatory seed manifest. Do not generate those seeds earlier.
