# UCT/MCTS reference implementation audit — v6.20

## Scope and decision

v6.19 correctly reclassified the old `hierarchical_ucb` comparator: it is not canonical UCT. v6.20 adds a separate, generic finite-horizon UCT implementation for explicitly specified finite-state MDPs in `src/aether_v6/uct_mcts.py`.

This implementation contains the structural elements absent from the old heuristic:

- persistent search nodes keyed by `(state, remaining_horizon)`;
- per-node action visit counts and empirical action values;
- UCB1 tree selection after initial action expansion;
- stochastic transition sampling from an explicit finite outcome distribution;
- expansion of previously unseen child states;
- random rollout closure to the horizon or terminal state;
- discounted return backup through all visited state/action edges.

An exact finite-horizon Bellman solver is included as a small-instance reference oracle.

## Validation

`tests/test_uct_mcts_v620.py` checks:

1. exact DP obtains the known optimum on a two-stage stochastic toy tree;
2. UCT creates persistent child nodes and accounts for all root simulations;
3. UCT selects the optimal root action with 8,000 simulations on the toy tree;
4. seeded reproducibility;
5. rejection of invalid transition probabilities;
6. rejection of invalid horizon/simulation configuration.

Targeted result: 5 tests passed. This is a structural and toy-problem validation, not a full performance benchmark.

## Critical applicability limitation

This is **not yet a canonical reproduction of Sezener & Dayan's UCT comparator** in their continuous-observation Gaussian bandit-tree setting. Their metareasoning state and computation-observation model must be represented faithfully; the current generic MDP requires a finite, explicitly enumerated transition distribution and hashable states. Discretizing continuous observations would introduce an approximation and must be separately justified, convergence-tested and matched to the paper's protocol.

Therefore:

- retain `hierarchical_ucb` as a development-only heuristic;
- retain this implementation as `finite_mdp_uct_reference`;
- do not rename it to canonical Gaussian VOC UCT;
- do not include either comparator as a canonical G4 baseline until the source-specific state, transition, rollout and budget semantics are reproduced.

## Remaining work

- Specify the metareasoning state representation and legal computation actions from the target paper.
- Determine whether its observation outcomes can be integrated exactly or require a controlled discretization.
- Validate transition/posterior updates against exact small instances.
- Reproduce the paper's rollout policy, terminal value and UCT exploration convention.
- Compare at matched simulation counts, actual computation counts and wall-clock budgets.
- Run paired root-seed policy evaluation and report uncertainty.

No confirmatory seeds were generated. G4 remains open.

## v6.21 extension: Gaussian observations

`src/aether_v6/gaussian_posterior.py` now implements exact multivariate Normal conjugate updates for `y = h.T q + epsilon`, with known covariance and Gaussian observation noise. `run_uct` also accepts a `sample_transition(state, action, rng)` callback for continuous rewards/observations, while preserving the finite-transition interface. `exact_finite_horizon_value` intentionally remains limited to finite explicitly enumerated outcomes. This is groundwork only: it does not establish source-faithful Sezener–Dayan search-graph, rollout, or benchmark fidelity.
