# AETHER v6 — Development Report

**Date:** 2026-12-01  
**Classification:** development-only; no confirmatory analysis or claims.

## 1. Work completed

- Wrote the sequential finite-horizon regret decomposition, assumptions, posterior-sampling independence condition, replanning-randomness averaging, and reference-error bounds.
- Implemented component estimators and a component-aware COMPUTE / PROBE / ACT router.
- Implemented a shared-budget prototype using absolute expected marginal reduction in R_comp per cost, with minimum-share floor and deadlines; CRR is not used.
- Implemented canonical task-specific BMPS, IDS/V-IDS, KG, Static/Dynamic VOC, and an independent BAMCP candidate.
- Implemented parent-enforced process deadline runner for H4.
- Added unit/property tests for decomposition closure, reference bounds, posterior leakage guards, method outputs, exact-DP calibration, and deadline termination.

## 2. Software checks

The current v6 test suite completed with **29 tests passing**. The suite covers:
- algebraic decomposition and reference-error bounds;
- component estimator closure on a toy finite posterior;
- independent Beta-Bernoulli IDS/V-IDS distributions and exact one-step KG;
- BMPS feature identities and multi-option metalevel DP;
- Static/Dynamic VOC posterior updates and nonnegative sampled VOC examples;
- BAMCP deterministic replay, no true-parameter API access, and agreement with exact DP on a tiny horizon-3 instance at 5,000 simulations;
- parent-process deadline success and timeout termination;
- shared-budget allocation and non-CRR input validation.

These tests validate code paths and small mathematical examples; they do not establish performance superiority or full fidelity across every published experiment.

## 3. Arena-Deep development pilots (G1 diagnostics)

All rows are development-only and stored in `arena_g1_pilot_v6.json`.

| Configuration | Roots | BAMCP − B1 mean | BAMCP − depth-2 mean | 95% empirical paired quantile interval vs depth-2 |
|---|---:|---:|---:|---:|
| H=8, K=4, 256 sims | 32 | +3.6970 | +0.1577 | [−3.7425, +6.1700] |
| H=10, K=5, 128 sims | 16 | +4.9144 | −2.7544 | [−6.9275, +3.0425] |
| H=8, K=4, 256 sims, independent BAMCP source | 24 | +2.9169 | −0.6373 | [−4.2706, +4.8169] |

The intervals above are empirical 2.5% and 97.5% paired-difference quantiles, not preregistered inferential CIs. BAMCP clearly improves on one-step B1 in these pilots, but it does **not** reliably beat depth-2 expectimax. Therefore G1 is **not passed** and no confirmatory seeds are authorized.

An earlier development command for 4,096-simulation comparisons exceeded the execution timeout. Its attempted seed roots 30001–30032 are retired from further pilot use and recorded in the seed ledger. No confirmatory roots were involved.

## 4. BMPS development pilots

BMPS now includes the published multi-option Beta-Bernoulli metalevel probability model: per-computation VOI1, global VPI, computation-relevant VPI-sub, cost, constrained weights, and Gaussian-process Bayesian optimization. It is compared to exact metalevel DP, meta-greedy, and full deliberation in a task-specific development pilot.

In the 32-root evaluation-development pilot after 30 BO trials, mean terminal return was:

| Method | Mean return | Mean computations |
|---|---:|---:|
| BMPS | 0.5775 | 4.25 |
| Meta-greedy | 0.5823 | 1.4375 |
| Blinkered | 0.5823 | 1.4375 |
| Exact metalevel DP | 0.5993 | 3.2813 |
| Full deliberation | 0.5237 | 8.00 |

This is a development diagnostic only. BMPS did not outperform meta-greedy, blinkered, or exact DP in this small run; blinkered happened to coincide with meta-greedy on these short-horizon roots. The tuning budget, Monte Carlo feature noise, and testbed parameterization require further audit before baseline parity can pass. Raw outcomes and BO trials are in `bmps_multi_pilot_v6_v2.json`.

## 5. IDS / V-IDS / KG pilot

On 20 development roots, five-arm, 50-period independent Beta-Bernoulli bandit:

| Method | Mean cumulative Bayesian regret |
|---|---:|
| Greedy | 5.2585 |
| Thompson sampling | 6.7608 |
| KG | 12.3858 |
| IDS | 4.9852 |
| V-IDS | 4.6492 |

These are small-sample development summaries, not inferential comparisons. The KG result illustrates the myopic one-step nature of the tested criterion in this horizon; it is not a general negative claim about KG. Raw per-root records are in `bandit_pilot_v6.json`.

## 6. Static / Dynamic VOC pilot

On eight development roots in the independent-Gaussian bandit-tree prototype (eight computations/root), mean objective simple regret was:

| Method | Mean simple regret |
|---|---:|
| Static VOC-greedy | 0.0524 |
| Dynamic VOC-greedy | 0.0454 |
| UCT | 0.0155 |
| Random computation | 0.0532 |

This pilot is too small to infer ranking. The Dynamic VOC value function uses nested Monte Carlo integration; integration error and the paper's stochastic-transition extensions remain unaudited. Raw rows are in `voc_pilot_v6.json`.

## 7. H4

A parent-process supervisor now starts a worker, measures the full process interval, and terminates it at the declared timeout. The timed callable can include root setup, inference, planning, environment transitions, scoring, and serialization. Unit tests demonstrate both successful return and forced termination. No H4 confirmatory or hardware-specific latency experiment has been run.

## 8. Baseline status

| Baseline | Implementation status | Remaining validation |
|---|---|---|
| BMPS | Canonical multi-option Beta-Bernoulli task implemented | Tune parity, exact/holdout checks, matched overhead |
| Static VOC | Implemented for independent-Gaussian bandit tree | Compare paper examples/equations and quantify MC error |
| Dynamic VOC | Implemented for independent-Gaussian bandit tree | Validate dynamic value estimates and nested-MC error |
| IDS | Implemented for independent Beta-Bernoulli arms | Canonical test cases, posterior-MC convergence, correlated-arm extension |
| V-IDS | Implemented for independent Beta-Bernoulli arms | Canonical test cases and variance estimator convergence |
| KG | Exact one-step KG for independent Beta-Bernoulli arms | Canonical numerical checks and matched benchmark integration |
| BAMCP | Independent root-sampled UCT planner; tiny exact-DP agreement test | Larger calibration ladder, reference behavior, hyperparameter parity |

## 9. Decision

**v6 remains development-only.** The mathematical framework is specified, baseline implementations have begun, and H4 enforcement is implemented, but G1 and G4 have not passed. BMPS performance parity is not established, the integrated AETHER meta-policy is not yet wired into the sequential benchmark, and no v6 confirmatory seeds have been generated. The next valid action is development redesign and fidelity review, not a confirmatory run.
