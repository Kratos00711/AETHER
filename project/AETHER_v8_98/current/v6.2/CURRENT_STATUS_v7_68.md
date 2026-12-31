# AETHER v7.68 — Current Status

**Date:** 5 December 2026  
**Active branch:** `current/v6.2`  
**Parent checkpoint:** v7.63  
**Current increment:** v7.64–v7.68 BAMCP Double-loop canonical-domain implementation and development integration

## 1. Completed

- **v7.64 — source-grounded Double-loop domain:** added `src/aether_v6/bamcp_double_loop_v764.py` with the deterministic nine-state/two-action task, true transition table, known state-action reward function, gamma=.95, 1,000-step environment horizon, and independent symmetric Dirichlet transition rows with alpha=1/9 for each of nine successor states.
- **v7.65 — independent prior validation:** added an analytic Dirichlet moment check and 50,000 fixed-seed Monte Carlo draws. Maximum component-mean error was 0.001047 and maximum component-variance error was 0.000538; both passed the predeclared tolerances. Result: `results/dev/bamcp_double_loop_prior_validation_v765.json`.
- **v7.66 — BAMCP planner integration:** added `src/aether_v6/bamcp_double_loop_planner_v766.py` with root sampling, per-simulation lazy transition-row sampling, history-indexed UCT, c=3, epsilon-greedy rollout epsilon=.5, and model-free Q-learning rollout values updated only from real observations. The Q-learning rate .1 is an explicit AETHER development setting, not a claimed source parameter.
- **v7.67 — end-to-end development smoke:** executed 1,000 real environment steps with 10 simulations/decision and depth cap 32. Total undiscounted reward was 250; this is one low-compute development trajectory, not a performance estimate or paper reproduction. Mean local planning time was 1.47 ms, p95 1.83 ms, maximum 46.12 ms. No claim is made that this reproduces the source's 0.25-second-per-step sweep.
- **v7.68 — independent source-mapping audit:** all 18 state-action transition rows match a separate literal reference; prior, known R(s,a), 1,000-step fixed-loop returns, and discounted geometric-series values pass. Artifact: `diagnostics/BAMCP_DOUBLE_LOOP_SOURCE_MAPPING_AUDIT_v768.json`.

## 2. Source-grounded domain details

The domain is transcribed from Guez, Silver & Dayan (2013), Figure 9(a), pp. 866–867, and cross-checked against Strens (1999), Figure 4.3 and Section 4.10:

- States 0–8; state 0 is the shared start; actions `a` and `b`.
- Right loop: `0 --a--> 1 --> 2 --> 3 --> 4 --> 0`; states 1–4 advance under either action; state 4 gives reward 1 for either action.
- Left loop: `0 --b--> 5 --b--> 6 --b--> 7 --b--> 8 --> 0`; at states 5–7, action `a` returns to state 0; state 8 gives reward 2 for either action.
- All other state-action rewards are zero.
- The source prior is a symmetric Dirichlet-Multinomial with each successor component alpha=1/|S|=1/9 (total row concentration 1).
- Source task settings include gamma=.95 and 1,000 environment steps.

Fixed-policy arithmetic checks: always-a returns 200 undiscounted reward over 1,000 steps; always-b returns 400. The corresponding discounted values from state 0 are checked against the exact geometric series.

## 3. Important fidelity boundaries

- The Python planner follows the structure of BAMCP Algorithm 1: root sampling, lazy sampling, UCT, and rollout learning. It is not the authors' C++ source implementation.
- Appendix B reports c=3, epsilon=.5, and 10–10,000 simulations. The exact rollout Q-learning rate used in the original implementation has not been confirmed; AETHER requires it as an explicit setting and used .1 only for the development smoke.
- The development smoke uses 10 simulations per decision and depth cap 32; it does not reproduce the 10–10,000 simulation sweep, source planning-time cap of .25 seconds/step, multi-run evaluation, or reported 387.6 ± 1.5 mean return.
- Reward is implemented as known R(s,a): both actions at state 4 yield 1; both at state 8 yield 2. This matches the paper's MDP definition and Figure 9(a) labels. Author-code parity remains to be checked.
- No SBOSS, BEB or BFS3 comparison panel was run.
- Grid5, Grid10 and Dearden's Maze remain unimplemented.

## 4. Validation

- New Double-loop domain/prior/planner/integration/source-map test modules: **28 passed**.
- Broader BAMCP + canonical-registry + canonical-reference + Gaussian-KG subset: **63 passed**.
- Current package test collection: **830 tests**, zero collection errors.
- Full 829-test suite was not run to completion and is not claimed as passed.
- Prior sampler Monte Carlo diagnostic: 50,000 draws, PASS.
- 1,000-step development integration smoke completed; see `results/dev/bamcp_double_loop_development_v767.json`.
- Source-mapping audit: all five checks PASS.
- Static validation: compileall passed; AST parsed 609 Python files with zero errors; 1,829 JSON files parsed successfully. One inherited historical file named `confirmatory_console.json` is a plain-text console log rather than JSON and was left unchanged. Workspace CI YAML parsed successfully.

## 5. G0–G6 status — unchanged

| Gate | Status | Main remaining condition |
|---|---|---|
| G0 | OPEN | Qualified independent human review of theorem/estimand and assumptions |
| G1 | NOT PASSED | Full planner must beat executed B1 and depth-d expectimax by a predeclared practical margin |
| G2 | OPEN / INCOMPLETE | Sequential/adaptive/nested-MC estimator calibration and reference-error coverage |
| G3 | OPEN / NOT DEMONSTRATED | Deployable allocator headroom/fairness under matched resources |
| G4 | OPEN / NOT PASSED | Canonical task/policy reproduction, tuning/resource parity, independent comparator sign-off |
| G5 | OPEN / INCOMPLETE | Full-path power/precision and end-to-end runtime feasibility |
| G6 | NOT FROZEN | Final preregistration and hash-frozen confirmatory manifests after G0–G5 pass |

No confirmatory seeds, confirmatory experiments, tuning campaign, gate promotions or paper drafting. Track B v4 remains frozen; historical Track A negative results and P0–P11 evidence remain unchanged.

## 6. Continuation

Read `STATE_v7_68_CONTINUATION.md` and `docs/AETHER_v7_64_to_v7_68_BAMCP_Double_Loop_Integration.md`. Next priority: author-code parity and the source planning-time/simulation sweep for Double-loop, then implement Grid5 and Grid10 with sparse Dirichlet-Multinomial semantics, followed by Dearden's Maze. Keep each domain's source facts, AETHER operationalizations and unresolved details separate.
