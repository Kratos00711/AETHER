# Arena-Deep v3 — implementation and validation report

**Date:** 30 November 2026  
**Status:** development prototype; no confirmatory experiments or seeds.

## 1. Implemented environment

Added `src/triage_b/arena_deep_v3.py`.

The environment is a finite-horizon project-selection problem over a validated directed acyclic dependency graph. A project can be built only after all prerequisites are complete. Each project belongs to a latent context governed by a Beta prior. `probe(context)` pays a cost and reveals an observation; `build(project)` consumes a decision step, updates the corresponding posterior count, and returns a base payoff, a success-contingent payoff, and any declared prerequisite-completion synergy. Agent stake scales project rewards. The environment simulator owns the latent context probabilities; policy functions receive only public state, posterior counts, and remaining horizon.

The public state consists of success/failure pseudo-counts, completed-project bitmask, and probed-context bitmask. Project IDs, context indices, prerequisites, finite payoffs, and acyclicity are validated.

## 2. Exact and exhaustive validation

The exact Bayes-adaptive DP uses the Beta-Bernoulli posterior-predictive probability and enumerates every legal action/outcome branch with memoization. A separate un-memoized exhaustive policy-tree evaluator computes the value of a supplied policy. A test-only exhaustive optimizer independently enumerates tiny instances and matches the DP optimum.

Tiny-instance test results:
- Exact DP optimum = **1.10** (floating-point representation: 1.0999999999999999).
- Un-memoized exhaustive optimal policy tree agrees to < 1e-12.
- Exact value of the DP policy agrees with its DP value to < 1e-12.
- Full-depth expectimax agrees with the exact Bayes-adaptive optimum to < 1e-12.
- Dependency legality, cycle rejection, policy API separation, and deterministic simulator seeding are covered by tests.

A full-episode Monte Carlo evaluation drew 2,500 latent worlds from the prior and ran 3 episodes per world:
- exact policy value: **1.1000**
- Monte Carlo estimate: **1.09717**
- world-clustered standard error: **0.00716**

This supports consistency between the simulator's fixed-latent-world sampling and the posterior-predictive DP on this tiny instance. It is a validation check, not a general proof for all possible configurations.

**Implementation audit correction:** the first version of the v3 transition code indexed the binary outcome in the opposite order from the documented `(successes, failures)` count convention. The exact-vs-exhaustive and full-depth tests exposed the issue. The transition was corrected before any G1/G3 diagnostic result was produced, and the complete test suite was rerun successfully. This correction is documented rather than hidden.

## 3. Full-episode computation-necessity structural diagnostic

Constructed a four-stage dependency chain with a terminal success-contingent reward. The first three stages have negative immediate value and are prerequisites for the terminal project. This deliberately creates a delayed payoff that a shallow planner cannot see.

Exact prior-expected policy values:

| Method | Expected full-episode value |
|---|---:|
| B1 one-step posterior-mean greedy | 0.000 |
| Depth-1 expectimax + B1 tail | 0.000 |
| Depth-2 expectimax + B1 tail | 0.000 |
| Depth-3 expectimax + B1 tail | 1.480 |
| Exact Bayes-adaptive DP | 1.480 |

This demonstrates that the v3 environment can encode a genuine multi-step planning requirement relative to depth-1/depth-2 lookahead. It does **not** establish G1: depth-3 expectimax solves this constructed chain exactly, and a posterior-sampled simulation planner has not yet been compared against a tuning-parity, compute-matched expectimax baseline on a branching family. The chain is a diagnostic fixture, not the confirmatory testbed.

## 4. Out-of-sample oracle allocation headroom diagnostic

Constructed six heterogeneous project-chain agents with chain lengths `[1, 2, 3, 4, 2, 3]` and stakes `[0.7, 1.0, 1.4, 1.8, 1.1, 1.6]`. Computation is represented by expectimax search-depth units (depth 0 is B1; depths 1–4 are progressively deeper searches). The shared budget is 12 depth units.

An oracle allocator chooses each agent's depth by solving a knapsack problem over the exact prior-expected value curves. Equal split assigns depth 2 to every agent. The allocation was selected from exact model values, then evaluated using 500 independent held-out latent-world roots per agent, with three episodes per world. The same held-out world/episode random streams were used for paired comparison.

| Metric | Equal depth split | Oracle depth allocation |
|---|---:|---:|
| Depth assignment | `[2,2,2,2,2,2]` | `[0,1,2,3,1,2]` |
| Total depth units used | 12 | 9 |
| Held-out mean reward per agent/root | 1.23830 | 1.61737 |

Paired held-out improvement:
- Mean: **+0.37907**
- 95% paired root bootstrap CI (10,000 resamples): **[+0.35327, +0.40547]**
- Positive paired roots: **500/500**

This is genuine out-of-sample headroom for the **depth-unit allocation abstraction** on the deliberately heterogeneous chain family. It is not yet G3: depth units are not measured simulation counts or end-to-end compute cost; the oracle uses exact value curves; and the family is a constructed diagnostic rather than a frozen broad testbed. The next allocator implementation must measure actual simulation work and end-to-end latency, and a learned allocator must be evaluated separately from the oracle upper bound.

## 5. Test suite and limitations

TrackB-local suite: **37 passed**. Pytest emitted one cache-permission warning; no test failed. Tests cover the new v3 environment and existing Track B modules. This run did not execute P0–P11 or Track A experiments.

Not yet implemented:
- posterior-sampled MCTS / simulation planner specifically for the v3 dependency-graph environment;
- simulation-count and wall-clock cost accounting for every candidate action;
- branching-factor and multi-context difficulty ladder beyond the diagnostic fixtures;
- robust multi-agent allocation under equal simulation and equal end-to-end budgets;
- a full G1 or G3 gate run.

No confirmatory seeds were generated or consumed. G1, G3, G4, G5 and G6 remain not passed. G2's prior calibration remains a separate development result and does not automatically validate the v3 estimators.
