# AETHER v6.21 — Gaussian posterior and continuous-outcome groundwork

## Implemented

- Added `src/aether_v6/gaussian_posterior.py` for exact conjugate updates of a multivariate Normal latent-value vector under linear Gaussian observations, including correlated covariance matrices.
- Predictive observation mean/variance and continuous observation sampling are exposed without discretizing outcomes.
- Extended generic `run_uct` to accept an optional `sample_transition(state, action, rng)` interface. Finite-outcome `transitions` remains supported. The exact Bellman helper remains finite-outcome only.
- Added tests for scalar closed-form updates, correlated updates against precision-matrix algebra, predictive moments, seeded sampling, PSD/uncertainty behavior, invalid inputs, and UCT with continuous Gaussian rewards.
- Targeted tests: **14 passed** in 0.87 seconds. `compileall` passed.

## Scope and limitations

This increment supplies mathematically exact Gaussian posterior primitives and a continuous-sampler hook for generic UCT. It does **not** yet implement the full Sezener–Dayan partial-search-graph semantics, rollout generation, computation selection, root return policy, or paper benchmark. The generic UCT remains a reference implementation, not a canonical Gaussian VOC MCTS reproduction. No discretization of continuous observations was introduced.

## Gate status

G0 independent human review: OPEN. G1 BAMCP advantage: NOT PASSED. G2 estimator calibration: OPEN. G3 allocator validation: OPEN. G4 canonical baseline fidelity: OPEN. G5 integrated comparison: OPEN. G6 confirmatory freeze: NOT FROZEN. No confirmatory seeds generated. Full integrated suite was not run in this increment; only targeted tests and compilation are verified.

## Next

Derive the paper-specific computation-state transition and rollout return semantics from Sezener & Dayan (2020), implement a small correlated-Gaussian bandit-tree reference, and validate posterior updates and root-action values against analytic/exact calculations before connecting it to UCT.
