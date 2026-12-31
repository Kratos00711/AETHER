# G1 method and benchmark-headroom audit — 30 November 2026

**Classification:** development-only; no confirmatory roots or outcomes used.

## 1. New posterior-sampling planner

Added `posterior_sampled_finite_horizon_policy` to `src/triage_b/posterior_sampling_v3.py`. At each public state it samples a context-probability vector from the public Beta posterior, solves the remaining finite-horizon MDP exactly for that sampled model, executes only the first action, observes the real outcome, and replans. It does not receive or inspect the simulator's latent `theta_star`.

This is a PSRL-style posterior-sampling policy with exact sampled-model planning. It is not BAMCP or MCTS. Work counters record posterior draws, expanded state-action pairs, generated model outcome transitions, and wall-clock separately.

Tests added in `tests/test_psrl_v3.py`; full TrackB-local suite: **44 passed**.

## 2. Branching benchmark result

On the existing 8-project `(2,3,3)` branching graph, horizon 5, 3 contexts, 240 common latent-world roots × 2 episodes:

| Method | Mean reward | World-clustered SE | Evaluation time |
|---|---:|---:|---:|
| B1 | 1.354760 | 0.018103 | 0.0292 s |
| Depth-2 expectimax | 1.367698 | 0.016853 | 0.0125 s |
| PSRL sampled-model DP | 1.361260 | 0.017981 | 3.4631 s |

Paired PSRL minus depth-2 expectimax: `-0.0064375`, root-bootstrap 95% CI `[-0.0231563, 0.0104792]`, positive roots `93/240`. PSRL expanded 1,251,360 state-action pairs / 2,502,720 model transitions over the evaluated episodes and spent 3.451 s planning. This is substantially slower and did not outperform expectimax. The candidate is therefore not a G1 solution on this graph.

Raw output: `results/trackB/dev/g1_psrl_sampled_model_dp_v1.json`.

## 3. A benchmark headroom failure was identified

On the same eight-project graph, exact Bayes-adaptive value is `1.38372296`. Depth-2 expectimax's measured mean is `1.36769792`, leaving only about `0.01603` raw reward between the observed baseline and the exact optimum. Under the existing normalizer `3.25`, this is approximately `0.00493`, far below the registered G1 required normalized gain `0.02`. Because no policy can exceed the exact optimum, the registered G1 margin cannot be achieved on this particular benchmark even by an optimal policy if the baseline expectation is representative.

A search over ordinary generated layered DAGs (saved as `results/trackB/dev/g1_benchmark_headroom_search.json`) found that depth-2 expectimax often exactly matches the Bayes-adaptive optimum on these instances. The current branching generator is therefore not reliably creating the long-horizon dependency that G1 is intended to test.

## 4. Delayed-reward structural stress family

Created an explicitly specified chain family in which prerequisite projects have a small negative immediate payoff and the terminal project has a large delayed payoff. Exact evaluation shows:

| Chain length / horizon | Exact optimum | Depth-2 expectimax | Depth needed to recover optimum |
|---:|---:|---:|---:|
| 4 | 1.950 | 0.000 | 3 |
| 5 | 1.925 | 0.000 | 4 |
| 6 | 1.900 | 0.000 | 5 |
| 7 | 1.875 | 0.000 | 6 |

The PSRL sampled-model planner attains the exact policy value on these deterministic structural fixtures. This is a proof-of-mechanism result only: the chain is deliberately constructed, its reward structure is simple, and it is not a representative broad benchmark. It does demonstrate that the testbed can be modified to expose the multi-step planning problem rather than relying on ordinary positive-payoff DAGs.

Raw outputs: `results/trackB/dev/g1_delayed_reward_benchmark_search.json` and `results/trackB/dev/g1_delayed_chain_psrl_diagnostic.json`.

## 5. Gate implication and next decision

G1 must **not** be marked passed. The new PSRL candidate fails to beat depth-2 expectimax on the original graph and is much slower. The original graph's headroom is too small for the registered effect size, while the delayed-reward chain demonstrates structural headroom but is too simple to serve alone as a confirmatory benchmark.

The defensible next development step is to preregister a *benchmark-family revision* before any confirmatory data: a mixture of randomly generated multi-branch delayed-reward DAGs with varied prerequisite depth, negative/positive investment tradeoffs, context overlap, and noise, alongside ordinary DAG controls. Verify exact-DP feasibility and ensure the baseline-to-oracle gap is large enough to make the registered margin attainable. Then tune all methods on separate development roots and perform compute matching using both operation counts and end-to-end wall-clock. Do not change the G1 effect threshold after seeing confirmatory results.

## 6. Test-scope note

`pytest -q tests` from the TrackB root passes 44 tests. Running bare `pytest -q` from the workspace root also collects archived reference tests without their original import paths and fails collection (`aether`, `triage`, and `scripts` imports unresolved). This is a collection-path issue in the read-only archived tree, not a TrackB-local test failure. The two scopes must remain separately reported.
