# AETHER v6.60 — Continuation State

**Date:** 3 December 2026  
**Active increment:** v6.60 — Canonical Baseline Fidelity Audit  
**Base:** Complete v6.59 integrated workspace.

## Resume sequence
1. Read this file, `CURRENT_STATUS_v6_60.md`, and `docs/review/AETHER_v6_60_Canonical_Baseline_Fidelity_Audit.md`.
2. Treat `docs/review/AETHER_v6_60_Baseline_Fidelity_Contract.json` as the current machine-readable comparator scope register.
3. Preserve all historical P0–P11, Track A, Track B v4/v5, and earlier v6 evidence unchanged.
4. Keep comparator roles separate: IDS/V-IDS/KG are information-acquisition policies; BMPS/VOC select computations; BAMCP is Bayes-adaptive planning. Do not create a universal leaderboard.
5. Keep generic finite-MDP UCT and `hierarchical_ucb` diagnostic-only; neither is canonical Sezener–Dayan Gaussian VOC UCT.
6. KG is one-step; do not describe it as multi-step optimal.
7. High-precision IDS reference support is 2–5 arms with all Beta shape parameters >= 0.5. Sub-0.5 inputs must be rejected by that reference.
8. Selected comparator tests: 98 passed across four batches; full integrated suite remains NOT RUN / NOT VERIFIED.
9. Keep G0 OPEN, G1 NOT PASSED, G2/G3/G5 OPEN, G4 OPEN / NOT PASSED, and G6 NOT FROZEN.
10. Do not generate environments, worlds, UCT searches, evaluation episodes, tune policies, generate seeds, or run confirmatory experiments until relevant approvals/gates permit it.

## Next dependency
The highest-value next step is to close source-level and numerical fidelity gaps by comparator in role-specific order, then complete a pinned-runtime full-suite run. Prioritize: (a) Static/Dynamic VOC rollout likelihood calibration and adaptive-sample bias; (b) BMPS full paper-grid protocol and independently checked BO settings; (c) IDS/V-IDS policy-level replication and online MC decision-error accounting; (d) BAMCP independent toy-reference/source audit and tuning parity. Qualified independent review remains required before gate changes.
