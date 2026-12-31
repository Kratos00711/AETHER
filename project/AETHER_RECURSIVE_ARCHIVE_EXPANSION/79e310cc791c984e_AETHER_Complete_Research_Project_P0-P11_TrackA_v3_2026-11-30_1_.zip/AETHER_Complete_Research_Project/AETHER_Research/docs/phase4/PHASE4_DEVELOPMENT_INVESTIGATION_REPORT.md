# P4 controlled THINK development investigation

**Project:** AETHER  
**Framework:** TRIAGE  
**Evidence class:** development-only; 8 seeds per policy × 12 policies; frozen test seeds untouched

## Investigation design

The controlled investigation isolates (1) CRR discount power, (2) Monte-Carlo versus exact finite-batch KG evaluation, and (3) the cost threshold λ. It uses 96 paired policy-seed episodes per method, five decisions per episode, a 24-simulation decision cap and batch size two. B5 and B6 are run on the same paired seeds.

**Important correction:** the earlier P4 pilot used `budget_constrained` mode. In that mode the stopping test is only whether the discounted index is positive; any strictly positive CRR multiplier leaves the stop decision unchanged. Therefore the earlier suggestion that CRR discounting caused the pilot underinvestment was not established. A preliminary power ablation in that mode confirmed identical actions/rewards for CRR powers 0, 0.5 and 1. The corrected ablation below uses `cost_penalised` mode, where CRR magnitude is compared with λ. The preliminary result is retained in `P4_DEVELOPMENT_INVESTIGATION_PRELIMINARY_BUDGET_MODE.json`.

## Results

| Variant | Mean cumulative reward | Mean simulations/run |
|---|---:|---:|
| P4_crr_mc_lambda_002 | 3.3958 | 24.06 |
| P4_sqrt_crr_mc_lambda_002 | 3.1354 | 31.73 |
| P4_no_crr_mc_lambda_002 | 2.2292 | 38.29 |
| P4_crr_exactkg_lambda_002 | 3.3125 | 24.08 |
| P4_crr_lambda_005 | 3.5312 | 16.60 |
| P4_crr_lambda_010 | 3.4635 | 11.21 |
| B5_KG | 2.6667 | 120.00 |
| B6_entropy | 2.5469 | 120.00 |

### Paired contrasts versus canonical CRR-MC, λ=0.02

Negative reward differences favour the canonical method; all intervals are stratified bootstrap CIs (resampling seeds within policy), and Holm adjustment covers the full comparison family.

| Variant minus canonical | Mean reward difference | 95% CI | Wilcoxon p | Holm p | Cohen dz |
|---|---:|---:|---:|---:|---:|
| P4_sqrt_crr_mc_lambda_002 | -0.2604 | [-0.8387, 0.3230] | 0.4487 | 1 | -0.085 |
| P4_no_crr_mc_lambda_002 | -1.1667 | [-1.9115, -0.4271] | 0.00683 | 0.04781 | -0.295 |
| P4_crr_exactkg_lambda_002 | -0.0833 | [-0.7552, 0.5781] | 0.9048 | 1 | -0.023 |
| P4_crr_lambda_005 | 0.1354 | [-0.5417, 0.8125] | 0.9823 | 1 | 0.038 |
| P4_crr_lambda_010 | 0.0677 | [-0.6771, 0.8177] | 0.8927 | 1 | 0.017 |
| B5_KG | -0.7292 | [-1.7969, 0.3333] | 0.1791 | 0.8957 | -0.128 |
| B6_entropy | -0.8490 | [-1.8906, 0.1928] | 0.1455 | 0.8727 | -0.148 |

### KG Monte-Carlo accuracy against exact finite-batch enumeration

For each posterior model, exact KG enumerates all ordered categorical response sequences. Monte-Carlo estimates use independent replicates. Errors are measured per action across posterior models and MC replicates.

**Batch size 2**

| MC samples | MAE | RMSE | Exact best-action agreement |
|---:|---:|---:|---:|
| 32 | 0.0742 | 0.1057 | 70.6% |
| 64 | 0.0543 | 0.0757 | 74.4% |
| 256 | 0.0250 | 0.0346 | 89.4% |
| 1024 | 0.0133 | 0.0184 | 91.2% |

**Batch size 4**

| MC samples | MAE | RMSE | Exact best-action agreement |
|---:|---:|---:|---:|
| 32 | 0.0494 | 0.0743 | 74.4% |
| 64 | 0.0352 | 0.0513 | 85.6% |
| 256 | 0.0170 | 0.0247 | 93.8% |
| 1024 | 0.0086 | 0.0127 | 98.1% |

## Interpretation

- The no-CRR variant used more simulations (38.29 vs 24.06) but had lower mean reward. Its paired difference was -1.1667 (95% CI [-1.9115, -0.4271], Holm-adjusted p=0.0478). This development result suggests CRR weighting is useful in the tested cost-penalised setting; it does not establish general superiority.
- The square-root discount was intermediate in simulation use and reward, but its paired interval included zero.
- Exact KG and Monte-Carlo KG at 64 samples produced similar reward and simulation use; the paired interval included zero. Exact enumeration is an exact implementation of the same sample-mean one-batch expected-improvement estimator, not a Gaussian KG equivalence or a full Bayesian posterior-update KG.
- Raising λ to 0.05 or 0.10 reduced simulations. Their reward differences from λ=0.02 were small and statistically inconclusive after Holm correction. Do not select λ by the largest sample mean; freeze it only after a pre-registered development decision.
- Comparisons against B5 and B6 had confidence intervals including zero and Holm-adjusted p-values above 0.87. P4 superiority over B5/B6 is not established.
- MC estimation error falls as sample count increases. At batch size four, the P5 historical setting of 32 MC samples has MAE 0.0494 and best-action agreement 74.4% against exact enumeration in this calibration. This is a meaningful estimator-noise limitation for P5; the historical P5 results are retained unchanged and must not be relabelled as exact-KG results.
- The cost-penalised investigation resolves part of the P4 reward/compute trade-off, but the small development sample is not a final performance gate.

## Canonical implementation decision

The canonical Arena-N KG remains Monte-Carlo posterior-predictive one-batch expected improvement, with the exact enumerator retained as a validation/reference path for batch sizes up to six. CRR power one remains the canonical discount. The λ=0.02 setting is the investigation reference only; it is not a preregistration freeze. Future P5 studies should include an MC-sample-count sensitivity or exact small-batch reference because the current 32-sample setting is noisy.

## Reproduction

Run `python -m triage.experiments.run_phase4_development_investigation`. Output: `results/phase4/P4_DEVELOPMENT_INVESTIGATION.json`.
