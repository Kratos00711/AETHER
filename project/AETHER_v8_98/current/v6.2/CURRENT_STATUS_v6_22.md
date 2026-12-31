# AETHER v6.22 — Gaussian metareasoning MDP integration

## Implemented

- Added `src/aether_v6/gaussian_metareasoning.py` with a restricted finite-horizon Gaussian metareasoning MDP.
- Computation actions observe continuous linear-Gaussian measurements of a correlated latent arm-value vector.
- Posterior states are immutable, hashable exact tuples; no lossy state quantization or observation discretization is used.
- Computation rewards are zero; terminal value is the maximum posterior arm mean.
- Connected the model to generic `run_uct` through its continuous `sample_transition` interface.
- Added validation for action labels, observation vectors, noise variances, posterior-state dimensions and state validity.
- Added `docs/Gaussian_Metareasoning_MDP_v6_22.md`.

## Validation

Targeted tests:

`PYTHONPATH=src pytest -q tests/test_gaussian_metareasoning_v622.py tests/test_gaussian_posterior_v621.py tests/test_uct_mcts_v620.py`

**19 passed in 4.58 seconds.** This includes a horizon-one UCT action-value comparison against an independently seeded 500,000-draw Gaussian reference, correlated posterior transition checks, state hashability, terminal-value checks, invalid-input tests, and the prior UCT/posterior regression tests.

Full integrated test suite: **NOT VERIFIED in this increment**. Only the targeted suite above is verified. Python compilation is run separately during packaging.

## Scope and limitations

This is a restricted finite-horizon Gaussian bandit metareasoning MDP with a fixed menu of linear-Gaussian computations and terminal posterior-mean recommendation. It is not a canonical reproduction of Sezener–Dayan's full partial-search-graph MCTS algorithm or paper benchmark. Generic UCT still uses its generic random rollout closure. Canonical search-graph semantics, paper-specific computation actions, rollout policy, benchmark examples, and matched tuning/runtime protocol remain outstanding.

## Gate status

G0 independent human review: OPEN. G1 BAMCP advantage: NOT PASSED. G2 estimator calibration: OPEN. G3 allocator validation: OPEN. G4 canonical baseline fidelity: OPEN. G5 integrated comparison: OPEN. G6 confirmatory freeze: NOT FROZEN. No confirmatory seeds generated; historical evidence unchanged.

## Next

Derive the paper-specific partial-search-graph state and rollout semantics from the original Sezener–Dayan source. Implement a minimal paper-aligned example and compare its exact computation values and root decisions against independently derived analytical values before attempting a canonical UCT/MCTS reproduction.
