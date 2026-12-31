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

## 1 December independent audit and repairs

- The v6 source was re-audited after reviewing the full project dossier and the user's Audit Phase Sync Review export.
- Corrected a serious VOC pilot information leak: prior means no longer expose latent leaf values; latent values are sampled from the prior and observations are generated around the fixed latent world.
- Vectorized the nested Monte Carlo Dynamic VOC calculation to make development sweeps tractable. Canonical reference-example validation and MC error calibration remain open.
- Separated true-world, planner, and observation RNG streams using domain-separated deterministic seeds.
- Corrected deadline queue result retrieval and changed the success smoke-test allowance to 15 seconds because cold `spawn` startup is part of the measured interval. This is not an H4 pass; short-deadline feasibility remains unresolved.
- Added corrected VOC development pilot on disjoint development roots 63009–63016. The old VOC pilot is retained but invalid for inference due to prior/latent leakage.
- Intermediate pre-v6.1 test suite: **39 passed** (run with `PYTHONPATH=src`). This is software validation only.
- SHA-256 manifest regenerated without a self-hash entry.
- No confirmatory roots generated or consumed; no historical P0–P11 / Track A / Track B v4/v5 source or results modified.


## v6.1 — BAMCP and PROBE source audit, 1 December 2026

A further source-level audit found a critical BAMCP tree-expansion defect: newly encountered nonterminal child states were rolled out but not registered in the UCT tree, so later simulations could not traverse them. Child nodes are now registered before rollout in both the main Arena BAMCP and delayed-commitment prototype. Diagnostics expose expanded node count and explicit search depth; tests verify multi-level expansion.

The original PROBE action was dominated because it returned the same single Bernoulli observation as HARVEST, while HARVEST also paid a reward. v6.1 replaces PROBE with a paid three-trial diagnostic batch. The exact DP now uses the Beta-Binomial predictive distribution; BAMCP and true-world evaluation use the corresponding batch observation semantics and separate random streams.

Corrected G1 development pilot: H=8, K=4, Beta(2,2), probe batch=3, depth-2 expectimax, BAMCP 1,024 simulations, exploration=1.4, 32 paired roots 83001–83032. Mean returns: B1=1.0125, depth-2 expectimax=4.06875, BAMCP=3.8175. BAMCP-minus-depth-2 mean=-0.25125, percentile paired bootstrap 95% interval [-0.931875, 0.445] (8 positive, 12 tied, 12 negative roots). BAMCP-minus-B1 mean=+2.805. A separate 8-root, 4,096-simulation diagnostic had mean difference -1.0875. **G1 remains not passed.**

All pre-repair BAMCP pilots are retained but cannot support faithful-BAMCP claims; all pre-batch PROBE pilots are historical and cannot support information-acquisition claims. Seed families are recorded as development-only. No confirmatory roots generated or consumed.

Latest complete test suite: **53 passed** with `PYTHONPATH=src`. This is software validation only, not evidence of algorithmic superiority or canonical baseline fidelity.

## v6.2 update — 1 December 2026

- Latest development copy: v6.2.
- Latest test suite: 56 passed.
- VOC now handles arbitrary root-group counts.
- Estimator API documents independent evaluation-world sampling and validates inputs.
- 24-instance exact-DP/BAMCP diagnostic: exact-optimal root action fraction 79.17% at 128 simulations and 91.67% at 512/2,048/8,192; two residual suboptimal cases remain. G1 remains not passed.
- See `CURRENT_STATUS_v6_2.md` and `docs/Audit_Repair_Addendum_v6_2_2026-12-01.md`.
