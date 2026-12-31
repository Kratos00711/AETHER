> **Status correction (28 Nov 2026):** This is the earlier T1 statistical-calibration study. It is retained as supporting validation and is **not** the official master-plan P4. Official P4 is the THINK router; see `PHASE4_THINK_SPEC.md` and `PHASE4_THINK_REPORT.md`.

# AETHER Statistical Calibration Report

## Scope

This report evaluates statistical calibration for the implemented T1 Bayesian categorical forecaster, P2 one-step EVPI Monte Carlo estimator, and P3 fixed-continuation multi-step rollout estimator. It is a prior-predictive study under the model's own stationary Dirichlet-categorical assumptions.

- Episodes: 12,000; horizon: 6; held-out forecast outcomes: 72,000
- Prior: [1.0, 1.0, 1.0]; seed: 20261127

## Predictive calibration

| Metric | Estimate | Episode-cluster bootstrap 95% CI |
|---|---:|---:|
| multiclass_brier | 0.636722 | [0.635245, 0.638201] |
| log_loss | 1.055955 | [1.053839, 1.058049] |
| top_label_ece_10bin | 0.005386 | [0.002618, 0.008857] |
| mean_classwise_ece_10bin | 0.005057 | [0.003628, 0.007241] |

Reliability-bin data are in `../../results/phase4/RELIABILITY_BINS.csv`.

## Posterior credible-interval coverage

| Nominal | Empirical | Intervals | Absolute error |
|---:|---:|---:|---:|
| 90% | 89.9194% | 216,000 | 0.0806% |
  Episode-cluster bootstrap 95% CI: [89.7140%, 90.1493%]
| 95% | 94.9495% | 216,000 | 0.0505% |
  Episode-cluster bootstrap 95% CI: [94.8045%, 95.0893%]

## P3 multi-step held-out interval coverage

- 95% fresh-trajectory return interval empirical coverage: 98.2707% (122,880 held-out returns); model-cluster 95% CI [98.1130%, 98.4099%]. This is conservative relative to nominal 95% coverage, consistent with discrete return support.
- 95% conditional-mean t-interval coverage: 95.1042% (960 intervals); model-cluster 95% CI [93.7500%, 96.5130%].
- Target is the fixed posterior-predictive-greedy continuation policy, conditional on sampled stationary theta; this is not Bayes-optimal full-episode regret.

## P2 EVPI Monte Carlo interval coverage

- Nominal 95% interval empirical coverage: 95.3125% (960 intervals); posterior-state cluster 95% CI [93.7995%, 96.9297%].
- Mean absolute error vs high-draw reference: 0.008645.
- 12 posterior states; 80 repeated estimates/state; 120,000 reference draws/state.
- Reference is numerical, not analytic; its own Monte Carlo error remains.

## Interpretation and limits

A calibrated result here means calibration under the stated correctly specified prior-predictive T1 generator. It does not establish robustness to misspecified priors, nonstationary/adversarial opponents, or arbitrary action-selection policies.

P3 shows near-nominal coverage for conditional-mean intervals and conservative coverage for fresh-trajectory return intervals in the tested fixed-continuation setting. This does not establish calibration for Bayes-optimal continuation, arbitrary policies, or model-misspecified opponents.

This report does not establish novelty or validate a complete THINK/PROBE/ACT controller. It does not turn Phase 0's conditional GO into a novelty claim.

### Reproducibility

Run `python scripts/run_statistical_calibration.py`. Outputs are saved under `results/phase4/`.
