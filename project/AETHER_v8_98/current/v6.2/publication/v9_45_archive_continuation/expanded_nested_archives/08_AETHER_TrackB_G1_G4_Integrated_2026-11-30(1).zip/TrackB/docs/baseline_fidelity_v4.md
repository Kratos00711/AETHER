# Baseline fidelity and inclusion audit — G4 v2

**Date:** 30 November 2026  
**Overall result:** restricted core-set tuning parity passed; full named-literature baseline parity **not passed**. Exclusions below are explicit; no approximate substitute is given a published method's name.

## Included core methods

| Method | Source/definition used | Implementation | Correctness/fidelity evidence | Status |
|---|---|---|---|---|
| B1 posterior-mean greedy | Exact one-step posterior-predictive expected immediate reward; stop is allowed | `src/triage_b/arena_deep_v3.py:b1_greedy_policy` | Legal-action and exact-DP comparisons in `tests/test_arena_deep_v3.py`; fixed method, no tunable parameter | Included; fixed baseline |
| Depth-d expectimax | Exact posterior-predictive branching to depth d, with declared B1 continuation tail | `src/triage_b/arena_deep_v3.py:depth_limited_expectimax_policy` | Full-depth expectimax equals exact Bayes-adaptive DP on tiny test instance; deterministic outcome transitions and legal action tests | Included; three candidate depths |
| Posterior-sampled rollout (proposed) | Root posterior draws; full-episode rollouts; sampled-model greedy continuation; public-state-only replanning | `src/triage_b/posterior_sampling_v3.py` | Reproducibility, legal action, transition accounting and no-true-theta API tests in `tests/test_posterior_sampling_v3.py`; explicitly not MCTS/BAMCP | Included; three candidate rollout budgets |
| Equal split | Same fixed rollout budget per agent | `src/triage_b/allocator_v2.py` and G3 runner | Allocation feasibility and fixed-budget tests in `tests/test_allocator_v2.py`; no tuning parameter | Included as allocation baseline |
| Oracle allocation | Exact conditional policy-value curves and latent-world privileged budget selection | `src/triage_b/allocator_v2.py` and G3 runner | Exact conditional evaluation; allocation feasibility and maximization tests | Upper-bound diagnostic only; not a competitor |

## Named methods reviewed and excluded

| Method | Source-defined behavior | Why not included under that name |
|---|---|---|
| BMPS | Bayesian metalevel policy search learns a metalevel policy over computation choices using metalevel features and training; it is not a hand-coded marginal-value heap | No faithful metalevel-MDP training pipeline, feature specification, or validated transfer implementation exists in this codebase. A KG or marginal-gain heuristic would not be BMPS. |
| Dynamic VOC (Sezener & Dayan) | Static/dynamic values of computation for MCTS; explicitly accounts for non-immediate future computations and non-immediate actions | Current rollout method has no MCTS search tree with the paper's computation-value recursion; adapting a rollout-budget curve would not reproduce the paper's method. |
| Canonical IDS | Selects environment actions by minimizing squared expected single-period regret divided by information gain (mutual information about the optimal action) | This is an online learning/action-selection algorithm, not directly a shared-computation allocator. A compute-action adaptation needs a separately derived objective and proof of fidelity; Track A's one-step IDS is not canonical sequential IDS. |
| Independent BAMCP | Bayes-adaptive MCTS with one sampled MDP/model per simulation, tree search, and value backups across sampled trajectories | The v3 posterior rollout is not a tree search; the stateful root-sampled MCTS prototype is not independently validated as BAMCP on the v3 family. The existing B8 is approximate BAMCP-style and cannot stand in for an independent implementation. |

Primary sources reviewed:
- Callaway et al., *Learning to Select Computations*, UAI 2018 / arXiv:1711.06892: https://cocosci.princeton.edu/papers/callawayLearningToSelect.pdf
- Sezener & Dayan, *Static and Dynamic Values of Computation in MCTS*, UAI 2020: https://proceedings.mlr.press/v124/sezener20a.html
- Russo & Van Roy, *Learning to Optimize via Information-Directed Sampling*, Operations Research 66(1), 2018: https://doi.org/10.1287/opre.2017.1663
- Guez, Silver & Dayan, *Bayes-Adaptive Monte-Carlo Planning*, JAIR 48, 2013: https://www.gatsby.ucl.ac.uk/~dayan/papers/guez_jair2013.pdf

## G4 decision

The restricted implemented core set is testable and receives a common tuning audit (see `docs/tuning_audit_v4.md`). The full literature comparator set remains incomplete. Therefore the overall G4 gate is **NOT PASSED** for the full Track B master-plan baseline suite. The exclusions are explicit and should be reflected in the paper's limitations; they must not be presented as completed comparisons.
