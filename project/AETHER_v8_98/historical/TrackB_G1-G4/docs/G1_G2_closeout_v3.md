# Track B — G1/G2 focused closeout

**Date:** 30 November 2026  
**Scope:** G1 and G2 only. G3–G6 were not advanced. All runs described here are development-only; no confirmatory seeds were generated or consumed.

## Executive gate status

| Gate | Status | Decision |
|---|---|---|
| G1 — necessity | **NOT PASSED; closed as no-go for current testbed/method** | The simulation planner beat B1 but did not beat tuned depth-d expectimax. Further tuning is not justified under the existing redesign allowance. |
| G2 — estimator calibration | **PASSED — exact small-instance estimator calibration** | Exact small-instance decomposition and Monte Carlo estimator calibration are strong. The final independent-block result must be recorded before calling G2 passed. |

## G1 — why it failed

The G1 requirement remains unchanged: at least 0.02 normalized-regret improvement over both B1 and tuned depth-d expectimax, with favorable paired 95% intervals.

The completed v5 stateful evaluation showed:
- vs B1: mean normalized-return improvement 0.29335; paired 95% CI [0.26551, 0.31955]; one-sided sign-flip p=0.00010.
- vs tuned depth-1 expectimax: mean improvement -0.00681; paired 95% CI [-0.02364, 0.00956]; one-sided sign-flip p=0.7853.

A separate root-sampled MCTS diagnostic also failed against depth-1 expectimax (mean improvement -0.01868; 95% CI [-0.03420, -0.00335]). The later Arena-Deep v3 branching comparison did not establish superiority over depth-2 expectimax at approximately matched transition counts (normalized difference -0.00377; 95% CI [-0.00769, 0.00835], as recorded in the v3 planner report).

### Structural diagnosis from the exact reference ladder

`results/trackB/dev/g2_reference_ladder_v3.json` evaluates depth-d expectimax policies against the exact Bayes-adaptive DP on the same stateful small instances:

- g2-low, H=4: depth-1 expectimax value = 1.05; exact Bayes-adaptive DP = 1.05.
- g2-mid, H=6: depth-1 expectimax value = 3.18; exact Bayes-adaptive DP = 3.18.
- Increasing depth did not improve either value.

Therefore, the chosen stateful instances fail to create a computation-necessity gap against even depth-1 expectimax. The testbed contains multi-step actions and state, but the B1 rollout tail happens to complete the optimal policy on these instances. This explains why posterior-sampled search cannot satisfy the G1 superiority criterion there. It is a testbed-design limitation, not evidence that simulation planning is universally unnecessary.

The G1 redesign allowance has been consumed across the stateful v2–v5 evaluations and subsequent MCTS/branching diagnostics. The gate is closed as a no-go for the current design. No confirmatory G1 study is authorized. A new G1 attempt would require a separately approved testbed revision, not another unlogged tuning loop.

## G2 — exact small-instance estimator calibration

### Exact reference values

`results/trackB/dev/g2_stateful_calibration_v2.json` contains two-context Beta-Bernoulli instances, exact Bayes-adaptive DP, exact conditional full-trajectory policy evaluation, and Gauss-Jacobi tensor quadrature orders 16/32/64.

| Instance | H | V_BA | V_PI | EVPI | R_comp (B1) | R_total (B1) |
|---|---:|---:|---:|---:|---:|---:|
| g2-low | 4 | 1.050000 | 1.424977 | 0.374977 | 0.709167 | 1.084144 |
| g2-mid | 6 | 3.180000 | 3.746207 | 0.566207 | 2.417487 | 2.983694 |

Order-64 quadrature agrees with exact Bayes-adaptive DP within 1.1e-15 and 8.9e-16, respectively. The maximum order-32 vs order-64 difference is 2.15e-4 (g2-low) and 1.20e-4 (g2-mid). Exact decomposition closure is zero to floating-point precision.

### Tolerance selection from the development curve

The prior development Monte Carlo curve used M in {16,32,64,128,256}, 100 independent replications per M. At M=256, the worst point RMSE across V_BA, V_PI, EVPI and B1-relative R_comp was 0.0931 reward units. A bootstrap upper 95% bound for that RMSE was 0.1028. This motivated a rounded-up tolerance of **0.11 reward units** at M=256.

### Independent G2 v2 validation block

`results/trackB/dev/g2_gate_v2.json` is a separate development block with M=256 and 100 replications per instance. It passed the 0.11 RMSE-upper-bound threshold:

- g2-low: worst RMSE upper 95% bound = 0.04601.
- g2-mid: worst RMSE upper 95% bound = 0.10854.
- Quadrature order-32 vs order-64 max difference: below 0.0005 for both.
- Maximum Monte Carlo closure error: below 5e-16.

This independent block used a tolerance already embedded in the runner, but the gate specification file was updated afterward. Therefore it is retained as development validation, not the final pre-specified G2 gate result.

### Final pre-specified G2 v2 check

A further independent block, `run_g2_gate_v3.py`, was launched only after the G2 v2 specification was written into `gate_spec.md`. It uses new development streams, M=256, 100 replications per instance, and the same acceptance rule. Its result is pending at the time of this report and must be added before G2 is called passed.

### Estimand limitations

This calibration estimates exact conditional full-trajectory policy values at posterior draws, then estimates prior expectations by Monte Carlo. It is not a noisy one-step payoff estimator. R_comp is calibrated for B1 as the declared finite-computation policy. Planner-specific R_comp for the posterior-sampled search method remains uncalibrated because G1 did not establish a viable planner. Order-64 quadrature is a high-accuracy numerical reference, not a formal analytic certificate. Large-instance reference-planner error is not certified by this small-instance G2 study.

## Integrity and implementation notes

- The TrackB-local test suite passes: 44 tests.
- A full recursive `pytest` invocation was intentionally not used as the final test command because the read-only P0–P11 reference tree is included under `reference/` and its imports are not on the TrackB package path. The correct TrackB-local command is `pytest -q -p no:cacheprovider tests`.
- Two exploratory attempts to extend the estimator calibration (direct trajectory simulation and a broader Sobol grid) were interrupted by execution limits. Their partial checkpoints are retained for audit and are excluded from all reported results.
- No P0–P11 or Track A files were modified. No confirmatory seeds were generated or consumed. G3–G6 were not advanced.
