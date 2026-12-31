# Stochastic bandit-tree environment — v6.24

## Source-derived benchmark specification

Primary source: Sezener & Dayan, *Static and Dynamic Values of Computation in MCTS*, UAI 2020, Section 6.1 and Appendix D. Official paper: https://proceedings.mlr.press/v124/sezener20a.html ; PDF: https://proceedings.mlr.press/v124/sezener20a/sezener20a.pdf ; supplementary PDF: https://proceedings.mlr.press/v124/sezener20a/sezener20a-supp.pdf.

The paper specifies a complete binary tree of depth 7 (128 terminal bandit arms). At each internal state, LEFT/RIGHT requests the corresponding child subtree; the requested subtree is reached with probability 0.75 and the other subtree with probability 0.25. At each computation step an agent samples one terminal arm. The objective is root simple objective regret, based on the ground-truth optimal root action value.

Two reward settings are specified:

1. Correlated arms: latent arm expected rewards are sampled jointly from a multivariate Normal with mean 1/2 and covariance from an RBF kernel with scale parameter 1. Observation noise is i.i.d. Normal with standard deviation 0.1.
2. Uncorrelated arms: latent expected rewards are independently sampled Uniform(0.45, 0.55). Observation noise is Normal with standard deviation 0.01.

## Implementation

`src/aether_v6/bandit_tree.py` adds:

- `BanditTreeConfig` for explicit benchmark parameters.
- `StochasticBanditTree` for one fixed latent-world instance.
- Stochastic transitions from any binary-path prefix.
- Terminal-arm noisy observations and complete rollout simulation.
- Exact bottom-up dynamic programming for ground-truth root action values and objective simple regret.
- Deterministic seeded instance generation for both reward settings.

The exact DP recursively computes, at each internal state, the optimal value as the maximum of the two transition-weighted child values. Root action values retain the requested-vs-other transition probabilities explicitly.

## Important kernel operationalization caveat

Appendix D specifies an RBF kernel with scale parameter 1 but does not state the coordinate embedding or parameterization convention in the extracted specification. To make experiments reproducible, this implementation embeds each binary leaf path as a 0/1 vector and uses the unit-amplitude kernel

`K[i,j] = exp(-||x_i - x_j||^2 / (2 * ell^2))`, with `ell=1`.

This is an explicit operationalization choice, not proof of exact equivalence to the authors' original implementation. The covariance convention must be checked against author code or further source detail before calling a result a faithful numerical reproduction. The kernel builder is exposed and configurable so the convention can be replaced without changing tree dynamics.

## Validation

`tests/test_bandit_tree_v624.py` checks:

- Exact depth-1 root Q-values against hand calculations.
- Exact depth-2 DP against an independent bottom-up calculation.
- 100,000-sample transition-frequency check for 0.75 requested-child probability.
- RBF symmetry, unit diagonal and positive semidefiniteness on a small tree.
- Reproducibility and 128-arm paper-scale configuration.
- Uniform reward support and 0.01 observation noise in the uncorrelated case.
- Rollout path/arm consistency and invalid input rejection.

Targeted validation: 13/13 bandit-tree tests passed; combined bandit-tree, PST, Gaussian posterior, Gaussian metareasoning and UCT regressions: 36/36 passed. Python compilation passed. The full integrated suite was not run to completion in this increment and remains NOT VERIFIED.

## Scope and outstanding work

This increment implements the environment and exact ground-truth evaluator only. It does not implement paper-specific VOC(phi_n) candidate selection, rollout-return posterior inference from the correlated prior, UCT-as-leaf-sampler integration, hyperparameter tuning, paper computation-budget grid, or baseline curves. No paper reproduction or performance claim is made. G4 remains OPEN / NOT PASSED; no confirmatory seeds are generated.

## v6.25 source-notation correction

A notation audit against Section 2 and Appendix D plus the supplement found that the reported observation-noise distributions `N(0, 0.1)` and `N(0, 0.01)` should be interpreted using variance as the second Normal parameter. v6.24 had treated these numbers as standard deviations. The active implementation now uses variance fields (`correlated_observation_noise_variance=0.1`, `uncorrelated_observation_noise_variance=0.01`) and derives the standard deviation by square root. Thus the active SDs are approximately 0.31623 and 0.1. The old v6.24 result JSON is retained as historical but must not be used as corrected benchmark evidence. See `docs/Stochastic_PST_VOC_Phi_v6_25.md`.
