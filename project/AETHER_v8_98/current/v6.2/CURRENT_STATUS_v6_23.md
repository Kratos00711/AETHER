# AETHER v6.23 — partial-search-tree value semantics reference

## Implemented

- Added `src/aether_v6/partial_search_graph.py` with a finite deterministic PST representation.
- Represents root-state actions, deterministic downstream transitions, immediate rewards, and terminal leaf state-actions.
- Repeated leaf keys share the same latent `Q*_0` state-action value; distinct leaves retain joint Gaussian posterior correlations.
- Implements static `phi_n` values by recursively taking maxima after substituting posterior mean leaf values.
- Implements dynamic `psi_n` values by joint Gaussian Monte Carlo over leaf values followed by recursive maxima; reports Monte Carlo standard errors.
- Implements a candidate leaf computation `y=Q*_0(leaf)+Normal(0,r)` with Gaussian posterior update.
- Implements a one-computation expected-post-static-value diagnostic for the Proposition 1 lower/upper bound.

## Validation

`PYTHONPATH=src pytest -q tests/test_partial_search_graph_v623.py`

**4 passed in 9.35 seconds.** Tests include the paper's two-room/boxes Jensen distinction (`E[max(X1,X2)] = 1/sqrt(pi)` for independent standard Normals), a correlated four-leaf Proposition 1 bound check, cross-leaf posterior updates, and invalid-input handling.

Python compilation: run separately during packaging. Full integrated suite: **NOT VERIFIED** in this increment.

## Scope and limitations

This is a minimal paper-aligned PST value-semantics reference based on Sezener & Dayan (UAI 2020), Sections 3–5. It is not the full paper algorithm or benchmark reproduction. Current tree transitions are deterministic; the paper's bandit-tree environment uses stochastic LEFT/RIGHT transitions with 0.75 probability to the selected subtree and 0.25 to the other. Dynamic values are Monte Carlo estimates. VOC-greedy candidate selection, the paper's UCT rollout subroutine, stochastic bandit-tree benchmark, paper hyperparameters, tuning grid and matched compute/time comparisons remain outstanding.

## Gate status

G0 independent human review: OPEN. G1 BAMCP advantage: NOT PASSED. G2 estimator calibration: OPEN. G3 allocator validation: OPEN. G4 canonical baseline fidelity: OPEN / NOT PASSED. G5 integrated comparison: OPEN. G6 confirmatory freeze: NOT FROZEN. No confirmatory seeds generated; historical evidence unchanged.

## Next

Implement the paper's stochastic bandit-tree transition model and leaf-return observation process; independently validate expected leaf values and root Bellman values. Then implement VOC(phi) for candidate leaf computations and connect UCT only as the leaf-sampling subroutine described in Section 5.
