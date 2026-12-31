# AETHER v7.73 — Current Status

**Date:** 5 December 2026  
**Active branch:** `current/v6.2`  
**Parent checkpoint:** v7.68  
**Current increment:** v7.69–v7.73 canonical BAMCP domain expansion

## 1. Completed

- **v7.69 — Double-loop source protocol:** explicit Appendix-B contract (10–10,000 simulations, epsilon=.5, UCT c=3, gamma=.95, 1,000 real steps, 0.25 s/step reference cap), source parity audit, and opt-in development sweep runner. A 10-step/10-simulation smoke completed with mean 5.971 ms and p95 6.322 ms per planning call; total return 1. This is not a paper reproduction.
- **v7.70 — Grid5/Grid10 true environments:** 5×5 / 10×10 cardinal-action grids, p_failure=.2, opposite reset/reward corners, source horizons 1,000 / 2,000. Operationalization: failed action stays in place; entering reward corner gives 1 and resets to start. Exact author-code transition semantics still need parity confirmation.
- **v7.71 — Sparse prior:** general Friedman–Singer Sparse-Dirichlet-Multinomial posterior predictive and sampling functions require caller-supplied support-size hyperprior; a separately labelled Strens restricted-support variant uses observed successors plus one uniformly selected novel successor. Guez's exact C++ support-size hyperprior remains unknown.
- **v7.72 — Dearden's Maze:** figure-transcribed 6×7 layout, 9 blocked cells, 33 walkable locations, three flags, start/goal locations, 264 augmented location/flag encodings, 0.1 perpendicular slip (split 0.05/0.05 as explicit symmetric operationalization), wall-bump self-loops, reward by collected flags on reaching goal, immediate reset to start. Figure connectivity and transition tests added.
- **v7.73 — Integrated benchmark registry:** source-vs-operationalization audit, published reference result registry, and readiness blockers for all four BAMCP standard domains.

## 2. Validation

- Focused canonical domain, sparse-prior, protocol, Double-loop and exact-reference regression set: **57 passed**.
- Current test collection: **843 tests**, zero collection errors.
- Python compilation passed.
- AST: **287 Python files, zero errors**.
- JSON: **1,318 files, zero errors**.
- Development Double-loop protocol smoke: 10 steps, 10 simulations per decision; not confirmatory.
- Dearden Maze layout: 33/33 walkable cells connected; state encoding round-trips all 264 indices.
- Historical preservation comparison against v7.68: 3,997 prior files; 0 missing; 0 modified; 11 new files; 0 historical/source-archive changes.
- Full 843-test suite was not run to completion and is not claimed as passed.

## 3. Canonical reproduction boundaries

- **Double-loop:** Python BAMCP follows root sampling, lazy sampling, UCT and learned epsilon-greedy rollouts. Author C++ parity and full 10–10,000 simulation/time sweep remain unverified. Q-learning alpha=.1 and max depth 256 are AETHER settings, not verified paper parameters.
- **Grid5/Grid10:** true environment mechanics are explicit; exact reward/reset and failure implementation need author-code confirmation. The prior support-size hyperprior is not known from the Guez main paper.
- **Dearden Maze:** Strens source specifies the 0.1 perpendicular slip, wall bump, flags, reward and immediate reset. Equal splitting across the two perpendicular directions is our transparent operationalization. Exact Guez prior and C++ parity remain unresolved.
- Published Guez Table 1 BAMCP reference values are stored as references only: Double-loop 387.6±1.5; Grid5 72.9±3; Grid10 32.7±3; Maze 965.2±73. No AETHER reproduction claim is made.
- SBOSS, BEB and BFS3 paper-matched panels have not been executed.

## 4. Research gates — unchanged

| Gate | Status | Remaining condition |
|---|---|---|
| G0 | OPEN | Qualified independent human review of theorem/estimand and assumptions |
| G1 | NOT PASSED | Full planner must beat executed B1 and depth-d expectimax by a predeclared practical margin |
| G2 | OPEN / INCOMPLETE | Sequential/adaptive/nested-MC estimator calibration and reference-error coverage |
| G3 | OPEN / NOT DEMONSTRATED | Deployable allocator headroom/fairness under matched resources |
| G4 | OPEN / NOT PASSED | Canonical task/policy reproduction, tuning/resource parity, independent comparator sign-off |
| G5 | OPEN / INCOMPLETE | Full-path power/precision and end-to-end runtime feasibility |
| G6 | NOT FROZEN | Hash-frozen preregistration/manifests after G0–G5 requirements are met |

No confirmatory seeds, confirmatory experiments, tuning campaign, gate promotions or paper drafting. Track B v4 remains frozen; historical P0–P11 and Track A evidence remain unchanged.

## 5. Next priority

1. Obtain/inspect author BAMCP C++ source and recover exact sparse-support hyperprior settings.
2. Reproduce Double-loop planning-time and multi-run return distributions.
3. Verify Grid5/Grid10 transition and reward-reset mechanics; then reproduce 1 s/step curves.
4. Verify Dearden Maze action-slip and prior implementation parity; then reproduce 1.5 s/step curve.
5. Add source-faithful SBOSS, BEB and BFS3 implementations and matched resource panels.
6. Keep external review pending; internal checks do not satisfy G0/G4 independent sign-off.

See `STATE_v7_73_CONTINUATION.md` and `docs/AETHER_v7_69_to_v7_73_Canonical_BAMCP_Domains.md`.
