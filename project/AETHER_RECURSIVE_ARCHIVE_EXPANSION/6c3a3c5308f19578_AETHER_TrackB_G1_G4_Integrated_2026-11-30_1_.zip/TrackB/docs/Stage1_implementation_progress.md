# Track B Stage 1 — Implementation Progress Note

**Status:** In progress; G1 not run.

## Implemented
`src/triage_b/arena_deep.py` adds a TrackB-local finite-horizon Bayesian response environment:
- K actions select K response contexts; K categorical opponent responses per context.
- Independent Dirichlet prior rows and per-agent specifications.
- Declared heterogeneity dimensions: horizon, prior concentration, payoff matrix, and stake.
- Generative environment with a private environment RNG and a latent `theta_star` that is not passed to planner functions.
- Exact Bayes-adaptive dynamic programming for small instances.
- B1 exact posterior-mean greedy action.
- Full-horizon trajectory estimator: internal posterior draw, complete simulated trajectory, count update, and replanning after every simulated response.

## Validation
Command:
`PYTHONPATH=src pytest -q tests/test_arena_deep.py tests/test_confirmatory_seed_config_guard.py`

Result: **6 passed**.

Tests cover horizon-one DP agreement, independent two-step enumeration, full-trajectory estimator reproducibility and multi-step returns, environment episode semantics, posterior-predictive rollout completion, and the existing confirmatory-seed config guard.

## Explicit limitations
- This is a finite Bayesian response-game testbed prototype, not yet the complete planned Arena-Deep integration with all stateful asynchronous readiness/deadline features.
- The estimator uses posterior-mean-greedy continuation; it is not a complete BAMCP/tree-search implementation.
- No G1 gate was run. No margin was selected after observing results. A committed gate specification must precede G1.
- No experiment seed roots were generated or consumed. Confirmatory seed family remains absent.
- Exact DP feasibility for the new testbed still needs a measured horizon ladder; previous T1 benchmarks do not automatically transfer.

## Next
1. Add multi-agent suite/resource-allocation wrapper and stateful/heterogeneous observation semantics.
2. Add independent exact-oracle cross-checks and simulator non-leakage tests.
3. Benchmark horizon ladder on the new implementation.
4. Commit G1 gate spec and development seed policy before running any G1 pilot.

## Exact-DP horizon benchmark on the new TrackB-local Arena-Deep

Saved output: `results/trackB/dev/benchmarks/arena_deep_dp_horizon_benchmark.json`

| Horizon | DP states | Runtime (s) | Status |
|---:|---:|---:|---|
| 4 | 715 | 0.0020 | completed |
| 8 | 24,310 | 0.1351 | completed |
| 16 | 2,042,975 | 11.9577 | completed |

The H=16 result is feasible on this runtime but materially slower than H=8. H=32 was not attempted for this new implementation because the previously measured T1 state-space growth makes a 20-second smoke timeout likely; it remains unmeasured here.

## Estimator calibration progress

Saved output: `results/trackB/dev/arena_deep_estimator_calibration.json`.

Target: exact posterior-predictive value of root action 0 followed by B1 replanning, horizon 4. Exact value = 0.3625.

| Posterior samples | Trajectories | Estimate | Absolute error | Runtime (s) |
|---:|---:|---:|---:|---:|
| 100 | 200 | 0.2650 | 0.0975 | 0.0049 |
| 500 | 1,000 | 0.3340 | 0.0285 | 0.0222 |
| 2,000 | 4,000 | 0.31375 | 0.04875 | 0.0880 |
| 5,000 | 10,000 | 0.3440 | 0.0185 | 0.2189 |

This development calibration is noisy and not monotonic at every M. It is a fixed-continuation estimator calibration, not an estimator validation gate for R_comp/EVPI and not a confirmatory result.

## Exact calibration oracle and test update
Added exact small-instance evaluators:
- `exact_b1_continuation_value`: forced root action then B1 replanning under posterior predictive transitions.
- `exact_per_theta_b1_value`: B1 expected return under a supplied, fixed latent response matrix.
- `exact_bayes_adaptive_value_given_theta`: known-parameter optimal value.

The final focused test command completed with **10 passed**. One incorrect hand-computed assertion was exposed by the test and corrected to the exact value 1/12. This is recorded transparently as test development, not hidden.

## Additional utilities added in the current work pass
- `MultiAgentSpec`: validates a non-empty heterogeneous suite with unique IDs.
- `exact_decomposition_small`: reports V_BA, posterior-draw V_PI, supplied-policy V_A, EVPI, R_comp, R_total and closure error for small-instance calibration.
- `marginal_value_per_cost`: allocation normalization with a minimum-share floor.
- Focused tests now report **11 passed**. A pytest cache permission warning is environmental; test assertions passed.
These are reusable primitives, not completed Track B methods or evidence that G1–G6 passed.


## Stage 1 v2 execution pass — 30 November 2026

### New exact baseline implementation
Added `exact_b1_value_from_state` and `depth_d_expectimax_action_values` / `depth_d_expectimax_action` to `src/triage_b/arena_deep.py`. The expectimax baseline expands exact posterior-predictive response branches to depth d and uses an explicitly declared terminal evaluator: exact continuation value of B1 replanning for the remaining horizon. At depth at least the remaining horizon, its action values match the exact Bayes-adaptive DP on tested small cases.

### New tests
- Full-depth expectimax agrees with exact DP.
- Depth-zero expectimax agrees with forced root action followed by exact B1 continuation.
- Invalid depth is rejected.
- Focused suite: **14 passed** in 0.24 s. This includes the pre-existing confirmatory-seed config guard.

### Development seed registry
Created `configs/trackB/development_seed_roots.json` with 64 fresh 64-bit roots from `secrets.randbits`, marked development-only. A textual screening scan across retained reference text found no numeric token collision; this scan is not a proof of complete historical-seed coverage. These roots have not been used in G1 or confirmatory experiments. Legacy calibration seeds remain separate and are not reused as G1 roots.

### G1 status remains NOT RUN
The current environment still lacks the full delayed-payoff/probe state machine and the proposed simulation planner with optimized contingent decisions. The new expectimax implementation is a valid small-instance baseline component, not a G1 result. No gate outcome is inferred from unit tests.
