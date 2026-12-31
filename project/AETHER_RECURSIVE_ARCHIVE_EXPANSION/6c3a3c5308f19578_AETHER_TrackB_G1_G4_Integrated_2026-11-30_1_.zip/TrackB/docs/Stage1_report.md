# Track B Stage 1 — Arena-Deep and G1 status

**Status:** Partial; G1 not run; no pass/fail decision.

## Work completed

- Audited the existing T1 repeated-game simulator and exact Bayes-adaptive DP in the read-only P0–P11 source copy.
- Confirmed that T1 is genuinely multi-step: choosing an action selects an opponent-response context; observations update the corresponding Dirichlet row; the exact Bellman state tracks nine response counts.
- Ran deterministic exact-DP horizon feasibility smoke tests with a 20-second per-horizon cap. Raw outputs are in `results/trackB/dev/benchmarks/t1_exact_dp_horizon_benchmark.json`.
- H=4 completed in 0.0012 s with 715 reachable states.
- H=8 completed in 0.1116 s with 24,310 reachable states.
- H=16 completed in 8.1721 s with 2,042,975 reachable states.
- H=32 did not complete within 20 s; the combinatorial count-vector state count is 350,343,565.
- The Track B-local Stage 0 guard test passes: `pytest -q tests` -> 1 passed.

## What is not complete

- The existing T1 environment is a useful exact-oracle seed, but it is not yet the planned Arena-Deep family with configured heterogeneous agents/stakes and an agreed multi-agent allocation interface.
- The existing multi-step estimator is a fixed-continuation evaluator, not a full Bayes-adaptive tree-search planner. It cannot be relabelled as the proposed planner.
- No full-trajectory Bayes-adaptive search planner has been implemented in `src/triage_b/`.
- No development-seed planner-vs-B1-vs-depth-d-expectimax comparison has been run.
- G1 margins cannot yet be frozen from development variance because the comparison methods and Arena-Deep task family are not implemented and calibrated.
- Therefore G1 is **not run**, not passed, and not failed. No gate outcome is claimed.

## Integrity

- No P9 seed, P9 raw result, P0–P11 file, or Track A v3 file was modified, replayed, or re-run.
- No Track B experiment seed was generated or consumed.
- No confirmatory config or manifest exists.
- The deterministic solver benchmark above is a feasibility smoke test only, not a confirmatory experiment.

## Required next work

1. Specify Arena-Deep state, transition, reward, posterior update, and heterogeneous-agent interface in TrackB only.
2. Add semantic equivalence tests linking the small-instance Arena-Deep DP to the simulator.
3. Implement a genuine Bayes-adaptive planner with private RNG isolation and a depth-d exact expectimax comparator.
4. Run development-only pilot data to estimate variance; then commit G1 gate margins before executing G1.
5. Stop after at most three development redesigns if G1 cannot pass its frozen criteria.

## Collection caveat

A broad pytest collection against the archived source tree was attempted but failed during collection because the archived test suite expected its repository-root `scripts` package on the import path. No archived test body or experiment was executed. The TrackB-local test suite passes independently.
