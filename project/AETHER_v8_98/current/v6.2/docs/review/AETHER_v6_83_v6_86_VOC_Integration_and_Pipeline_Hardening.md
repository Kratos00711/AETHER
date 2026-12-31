# AETHER v6.83–v6.86 — VOC Comparator Integration and Pipeline Hardening

**Date:** 4 December 2026  
**Base:** v6.82 full integrated workspace  
**Active branch:** `current/v6.2`  
**Classification:** development software integration and regression validation only.

## Executive summary

This checkpoint advances four increments together:

- **v6.83:** audited VOC execution semantics and its exact resource-accounting contract.
- **v6.84:** implemented an end-to-end static/dynamic VOC episode adapter using the canonical comparator runner.
- **v6.85:** added conditional phase execution so early-stopping methods do not accrue fabricated no-op inference/environment phase time.
- **v6.86:** hardened the integration with legacy-equivalence, stopping, quadrature and zero-budget tests; synchronized project status and manifests.

The VOC adapter preserves the existing `GaussianBanditTree.run` outputs on tested development fixtures. This is software-semantic equivalence, not a scientific result or resource-parity demonstration.

## 1. v6.83 — VOC source and measurement audit

The inspected implementation is a restricted Gaussian bandit-tree metareasoning model, not general search-graph VOC.

- Candidate computation scores every leaf in the current tree.
- Static VOC uses backed-up posterior means.
- Dynamic VOC uses nested Monte Carlo estimates of posterior expected maxima.
- The exact all-zero stopping condition is supported only with the deterministic quadrature backend.
- `nonpositive_mc` is a noisy development heuristic and is not equivalent to the paper's mathematical all-zero stopping rule.
- A selected computation generates a posterior-predictive observation and updates that leaf's Gaussian posterior.

The native work unit is `voc_leaf_computations`. `inference_actions` records the number of candidate-leaf VOC evaluations. These are not environment transitions, posterior draws, or UCT simulations.

## 2. v6.84 — End-to-end VOC adapter

Added `src/aether_v6/voc_pipeline_v683_v684.py`.

The adapter:
- supports static and dynamic VOC;
- supports MC and quadrature scoring backends;
- preserves fixed, nonpositive-MC and all-zero stopping semantics;
- clones the caller's tree so the supplied object is not mutated;
- records setup, inference, environment update, scoring and test phases;
- records candidate-leaf evaluation counts and method-native unit;
- binds the development seed and complete supplied world configuration into provenance hashes;
- independently measures whole-pipeline wall time.

A zero-computation budget remains valid and correctly records no native-work measurement.

## 3. v6.85 — Conditional phase execution

Added an optional `when` predicate to `PhaseCall`. When false, the phase is omitted entirely: it is not invoked, timed as an algorithm phase, or represented as a zero-duration placeholder.

This matters for early stopping. The original fixed phase list could otherwise continue running no-op inference/environment callbacks after the algorithm had stopped, inflating orchestration overhead and mislabelling it as algorithm work.

The predicate is evaluated sequentially after prior phases, so it can depend on actual stopping state.

## 4. v6.86 — Regression and semantic-equivalence checks

Tests compare the adapter output with the existing `GaussianBanditTree.run` implementation for:
- static and dynamic VOC;
- fixed-budget and nonpositive-MC stopping;
- quadrature all-zero stopping;
- zero computation budget;
- invalid all-zero/MC configuration;
- conditional phase omission.

The VOC native count is cross-checked against the aggregate candidate-leaf evaluation count by the adapter. The resource schema marks VOC native-count consistency as adapter-checked because the episode-total count is known only after sequential early stopping has completed.

## 5. Validation

- New/combined comparator pipeline + VOC + bandit tests: **36 passed**.
- Additional baseline instrumentation, BMPS resource accounting, DP resource probe and BMPS tuning tests: **34 passed**.
- Total selected regression tests: **70 passed**.
- Python compilation: passed for `src` and `tests`.
- AST parse: 169 Python files passed.
- JSON parse: 1,261 package JSON files passed.
- Isolated resource-harness / resource-sampling suite: **NOT VERIFIED**; the attempt exceeded the available execution window and was interrupted.
- Full integrated suite: **NOT RUN / NOT VERIFIED**.

No benchmark-scale workloads, fresh seed families, confirmatory runs, tuning, or gate promotions were performed.

## 6. Remaining integration coverage

- Bayesian bandit episode family: integrated (v6.82).
- Static/dynamic Gaussian-tree VOC episode family: integrated (this checkpoint).
- BAMCP/UCT: source/API inspected, no complete family adapter yet.
- BMPS: dedicated protocol instrumentation exists; complete canonical family integration remains outstanding.
- Exact DP: call-level instrumentation exists; complete canonical family integration remains outstanding.
- DQN: training/evaluation instrumentation exists; complete canonical family integration remains outstanding.

Do not describe this checkpoint as full comparator resource parity.

## 7. Gate status

Unchanged:
- G0 OPEN
- G1 NOT PASSED
- G2 OPEN / INCOMPLETE
- G3 OPEN / NOT DEMONSTRATED
- G4 OPEN / NOT PASSED
- G5 OPEN / INCOMPLETE
- G6 NOT FROZEN

## 8. Next checkpoint

Proceed with BAMCP/UCT source-level audit and a narrow integration plan. Keep canonical finite-horizon UCT distinct from the root-sampled BAMCP variant and from the restricted `hierarchical_ucb` heuristic. Do not relabel the latter as canonical UCT/MCTS.
