# G2 calibration finding — v6.3 development diagnostic

**Date:** 1 December 2026  
**Status:** Partial calibration evidence; G2 remains OPEN.  
**Classification:** Development-only simulation study; no confirmatory seeds or protocol freeze.

## 1. Question

Do the current plug-in estimators
- `EVPI_hat = mean_w[max_a Q(w,a)] - max_a mean_w[Q(w,a)]`,
- `Rcomp_hat = max_a mean_w[Q(w,a)] - mean_w[Q(w,A_pi)]`, and
- `Rtotal_hat = mean_w[max_a Q(w,a) - Q(w,A_pi)]`

recover known population quantities under independent evaluation worlds and an independently sampled randomized policy?

## 2. Exact finite-world design

Two finite latent-world distributions were used. Their population action values and policy probabilities are known exactly, so the population EVPI, computational regret and total regret are exactly calculable.

**Unique-best case:** six world types, three actions, population means `[0.5200, 0.6042, 0.5422]`, unique Bayes-best action 1, randomized policy probabilities `[0.45, 0.35, 0.20]`. Truths: EVPI `0.25820`, R_comp `0.05029`, R_total `0.30849`.

**Tied-best case:** four equally likely world types with action values `[[1,0],[0,1],[0.5,0.5],[0.2,0.2]]`; both actions have population mean `0.425`. Policy probabilities `[0.5,0.5]`. Truths: EVPI `0.25000`, R_comp `0.00000`, R_total `0.25000`.

For each replicate, evaluation worlds were sampled independently from the known distribution and policy actions were independently sampled from the fixed policy distribution. The same evaluation-world sample was used for the plug-in component estimates, as in the current API.

## 3. Results — unique best action

2,000 Monte Carlo replicates per sample size.

| Evaluation worlds | EVPI bias | R_comp bias | R_total bias | 95% normal CI coverage (EVPI / R_comp / total) |
|---:|---:|---:|---:|---:|
| 32 | -0.00962 | +0.01080 | +0.00118 | 96.85% / 95.70% / 93.45% |
| 64 | -0.00271 | +0.00186 | -0.00085 | 96.95% / 96.70% / 94.50% |
| 128 | -0.00061 | +0.00032 | -0.00030 | 95.25% / 95.70% / 94.25% |
| 256 | +0.00011 | +0.00018 | +0.00029 | 94.65% / 94.70% / 95.35% |
| 512 | +0.00001 | -0.00020 | -0.00019 | 94.70% / 95.70% / 95.20% |
| 1,024 | +0.00005 | -0.00014 | -0.00010 | 96.05% / 96.20% / 94.35% |
| 2,048 | +0.00003 | +0.00003 | +0.00007 | 95.05% / 94.35% / 94.00% |

The finite-sample component biases at small n are opposite-signed: the sample maximum of action means tends to overestimate the Bayes value, depressing plug-in EVPI and inflating plug-in R_comp. The sum closes sample-wise and estimates total regret with much smaller bias in this design.

## 4. Results — tied best actions

3,000 Monte Carlo replicates per sample size. The table reports bias and empirical coverage of the same influence-function normal intervals, using action 0 as the arbitrary reference action in the influence-function calculation.

| Evaluation worlds | EVPI bias | R_comp bias | 95% normal CI coverage (EVPI / R_comp / total) |
|---:|---:|---:|---:|
| 32 | -0.04841 | +0.04907 | 92.93% / 92.83% / 91.10% |
| 64 | -0.03578 | +0.03492 | 93.33% / 94.20% / 93.40% |
| 128 | -0.02427 | +0.02476 | 95.20% / 94.90% / 94.37% |
| 256 | -0.01728 | +0.01790 | 94.40% / 94.27% / 94.87% |
| 512 | -0.01277 | +0.01272 | 95.67% / 95.03% / 95.77% |
| 1,024 | -0.00894 | +0.00873 | 95.17% / 95.03% / 95.10% |

At a tie, the max functional is non-smooth. The arbitrary single-best-action influence-function approximation is not justified in the same way as the unique-best case. Small-sample component bias is substantial and opposite-signed; nominal normal intervals are also less reliable at the smallest sample sizes.

## 5. Interpretation and required repair

1. The current plug-in EVPI and R_comp estimates should not be described as individually unbiased finite-sample estimators.
2. The exact sample identity `R_total_hat = EVPI_hat + R_comp_hat` holds by construction when all three use the same worlds and action sample. This closure does not validate either component separately.
3. Near ties and exact ties need explicit treatment. A unique-best delta-method interval is not a general-purpose confidence interval for the max-of-means functional.
4. Candidate next methods: (a) paired nonparametric bootstrap over independent evaluation-world rows, recomputing the entire max operation in each resample; (b) simultaneous confidence bounds for all action means and a confidence interval for the expected per-world maximum; (c) bias-aware reporting of the shared Bayes-value reference term. These candidates require their own coverage validation before adoption.
5. The experiment is a finite discrete diagnostic, not a validation of sequential posterior-state estimators, nested planning uncertainty, adaptive policy selection or the full AETHER allocator.

## 6. Reproduction

Script: `experiments/g2_plugin_estimator_calibration.py`  
Recorded result: `results/dev/g2_plugin_estimator_calibration_v6_3.json`

Example:
```bash
PYTHONPATH=src python experiments/g2_plugin_estimator_calibration.py --replicates 2000
```

The stored tied-case run used 3,000 replicates; the default script uses the same configurable replicate count for both cases. The script is a development diagnostic and must not be mistaken for a preregistered confirmatory experiment.

## 7. Gate decision

**G2 remains OPEN / NOT PASSED.** This diagnostic finds and quantifies finite-sample component bias, especially under tied best actions. The next development step is to validate a bias-aware and tie-robust interval/estimator, then extend calibration to sequential posterior states and action-selection randomness. No confirmatory seeds were generated or consumed.


## 8. v6.4 tie-robust interval repair (development)

A new utility, `src/aether_v6/g2_intervals.py`, implements finite-sample Hoeffding intervals with Bonferroni simultaneous action-mean bounds. The interval for `max_a E[Q_a]` is obtained from simultaneous intervals for every action mean, so it does not select one arbitrary best action and remains valid under exact/near ties. EVPI and R_comp intervals combine this bound with scalar Hoeffding intervals for the per-world perfect-information value and independently sampled policy value. R_total uses the paired per-world regret sample directly. Bounds must be known support bounds (default [0,1]); independence of evaluation-world rows and policy actions is a caller-side contract.

A 1,000-replicate development coverage experiment was run for unique-best and tied-best finite worlds at n=32,64,128,256. Empirical coverage was 100% for EVPI and R_comp in both cases; R_total coverage in the tied case ranged 99.6%-99.9%. These conservative intervals are substantially wider than nominal 95% intervals: for example, tied-case EVPI mean width was 0.737 at n=32 and 0.384 at n=256. This is evidence of conservative finite-sample behaviour on these two known distributions, not a universal calibration proof and not sequential-state validation.

Reproduce with `PYTHONPATH=src python experiments/g2_tie_robust_interval_calibration_v6_4.py --replicates 1000`. Raw output: `results/dev/g2_tie_robust_interval_calibration_v6_4.json`. Unit tests include exact truth containment for both cases and invalid-bound rejection.

**Interpretation:** this repairs the *interval construction* for the max-of-means non-smoothness under the stated bounded-iid assumptions; it does not remove plug-in point-estimator bias, make intervals narrow, validate nested Monte Carlo, or complete G2. G2 remains OPEN / NOT PASSED pending sequential posterior-state, adaptive-policy, nested-MC and allocator-facing calibration.


## 9. BMPS feature cross-check on conjugate closed forms

The multi-option BMPS feature implementation was also checked on independent Uniform(0,1) posterior arms (Beta(1,1)), for k=2,3,4,5. In this symmetric case, the current best posterior mean is 1/2; exact one-step VOI1 is 1/12 per arm; global VPI is k/(k+1)-1/2; and each VPI-sub feature is 1/8. A million-draw diagnostic produced global VPI approximately 0.1671, 0.2499, 0.3001, 0.3331 for k=2..5, and VPI-sub approximately 0.125 for each arm. Automated tests now check these formulas (with Monte Carlo tolerance for VPI/VPI-sub). This is a focused feature-level cross-check, not yet a full reproduction of the paper's task suite, BO training protocol, or performance results.
