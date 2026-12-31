# Partial-search-tree value semantics reference — v6.23

## Source and scope

This implementation is derived from Sezener & Dayan, *Static and Dynamic Values of Computation in MCTS*, UAI 2020, Sections 3–5 (PMLR 124, pp. 31–40; DOI/source: https://proceedings.mlr.press/v124/sezener20a.html).

The paper defines a root state `s_rho`, a finite planning depth `n`, and the set `Gamma_n(s_rho)` of leaf state-actions reachable in exactly `n` environment steps. Each leaf state-action has an uncertain optimal value `Q*_0(s,a)`. A candidate computation is one leaf state-action; its observation is `O_(s,a) = Q*_0(s,a) + epsilon`, with known noise distribution. Computation outcomes can be correlated through the joint prior over leaf values.

`src/aether_v6/partial_search_graph.py` implements a restricted deterministic-transition PST evaluator:

- `PSTNode` represents a state in the partial search tree.
- `PSTAction` represents an edge with an immediate reward and either a child node or a terminal leaf key.
- Repeated leaf keys represent the same leaf state-action; distinct leaf values can be correlated by the joint Gaussian posterior.
- A leaf computation samples `y = Q*_0(leaf) + Normal(0, r)` and applies the exact Gaussian conjugate update.

This is a **minimal paper-aligned value-semantics reference**, not a reproduction of the paper's full MCTS/VOC algorithm or benchmark.

## Implemented value functions

For a posterior over the leaf vector `Q*_0`, the static root-action values are evaluated by replacing each leaf value with its posterior mean and then recursively applying the deterministic Bellman max/discount/reward recursion:

`phi_n(s_rho,a | omega) = recursive_tree_value(a; E[Q*_0 | omega])`.

The dynamic root-action values are estimated by joint posterior sampling, recursively applying the max operator for each sampled leaf vector, then averaging:

`psi_n(s_rho,a | omega) = E[Upsilon_n(s_rho,a | omega)]`.

The code returns Monte Carlo standard errors for `psi_n`; it does not label these estimates exact. Joint Gaussian draws preserve the covariance structure across leaf state-actions.

For one preselected leaf computation, `expected_one_computation_static_values` estimates the expected static values after the noisy observation and posterior update. This is used to test the Proposition 1 sandwich from the paper:

`psi_n >= E[phi_n after any fixed finite computation sequence] >= phi_n`.

The implementation currently tests the one-computation case. It does not yet implement the full candidate-computation VOC-greedy policy, the paper's UCT subroutine for rollout sampling, or the full stochastic-transition bandit-tree environment.

## Independent checks

`tests/test_partial_search_graph_v623.py` contains:

1. A two-room/box Jensen counterexample: two independent `N(0,1)` leaves in one root branch have static value 0 but dynamic value `E[max(X1,X2)] = 1/sqrt(pi)`; a single-box branch has dynamic value 0.
2. A correlated four-leaf example checking the expected-post-computation static values against the static/dynamic bounds, with Monte Carlo standard errors recorded in assertions.
3. A leaf-observation test showing that an observation updates correlated unobserved leaf values.
4. Invalid tree/index/action validation.

Targeted result: 4 tests passed in 9.35 seconds.

## Explicit limitations and next work

- Only deterministic finite PST transitions are represented. The paper's bandit-tree experiment has stochastic transitions: selecting LEFT/RIGHT reaches the requested subtree with probability 0.75 and the other subtree with probability 0.25.
- The dynamic value is Monte Carlo estimated, not evaluated by the paper's isotropic upper-bound/local-sensitivity approximation.
- No VOC-greedy candidate selection or all-zero stopping implementation is added here.
- No UCT leaf sampler is connected to the PST computation model yet.
- No paper hyperparameters, covariance kernel, noise settings, grid-search schedule, or experiment curves are claimed reproduced.
- Full integrated test suite is not verified in this increment; only targeted tests and compilation are reported.

The next implementation should add the paper's stochastic bandit-tree transitions and leaf-return sampling, then implement VOC(phi) for one computation using the multivariate Normal expected-maximum calculation. Only after those components are independently checked should we connect the UCT base sampler and reproduce the paper's experimental grid.
