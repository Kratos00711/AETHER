> **Status correction (28 Nov 2026):** This protocol governs the supporting T1 calibration study, not official master-plan P4. Official P4 is the THINK router; see `PHASE4_THINK_SPEC.md`.

# Phase 4 — Statistical calibration protocol

## Objective

Evaluate statistical calibration of the implemented T1 Bayesian forecaster and the P2/P3 Monte-Carlo estimators. This phase is deliberately restricted to the stationary contextual categorical T1 data-generating process and the fixed-continuation policy already specified in Phase 3. It does not implement or validate a complete THINK/PROBE/ACT controller.

## A. Held-out categorical forecasts (P1 posterior predictive)

- Generate 12,000 independent episodes. For each episode, draw three opponent response rows independently from the same Dirichlet(1,1,1) prior used by the forecaster.
- Run six rounds. Select the context/action uniformly at random so that all three response contexts are sampled without conditioning on forecast confidence.
- Before observing each response, record the posterior-predictive three-class probability vector. Then record the held-out response and update only the selected context row.
- Evaluate multiclass Brier score (sum of squared class errors), log loss, top-label 10-bin ECE, and mean classwise 10-bin ECE.
- Report 95% episode-cluster bootstrap intervals (300 resamples), preserving within-episode dependence.

## B. Dirichlet posterior interval coverage (P1)

After each observed response, compute equal-tailed 90% and 95% marginal credible intervals for all three coordinates of the selected context's Dirichlet posterior. Check whether the true latent row probabilities lie inside. Report marginal prior-predictive coverage and episode-cluster bootstrap intervals. These repeated intervals are dependent; do not interpret them as independent Bernoulli trials.

## C. P2 one-step EVPI Monte-Carlo interval coverage

- Select 12 posterior count states from the simulated episodes.
- For each state, compute a high-draw 120,000-sample numerical EVPI reference.
- Generate 80 independent estimates, each from 512 posterior draws. Construct nominal 95% normal Monte-Carlo intervals using the sample standard error of `max_a Q_a(theta)`; the analytic posterior-mean baseline contributes no Monte-Carlo error.
- Assess coverage against the high-draw reference, and bootstrap by posterior state.
- This is a numerical-reference experiment, not an analytic EVPI proof. Reference integration error is nonzero and is not included in the nominal intervals.

## D. P3 multi-step fixed-continuation intervals

- Use prior Dirichlet(1.2,1.0,0.9), horizons 2 and 3, 160 posterior-sampled stationary models, and 256 rollout replicates for each forced root action.
- Split the rollout replicates into 128 training and 128 held-out trajectories.
- Construct 95% empirical predictive intervals for a fresh trajectory return using training trajectories; assess held-out trajectory coverage.
- Construct 95% Student-t intervals for the conditional mean return and check whether the exact enumerated fixed-continuation Q lies inside.
- Bootstrap coverage by posterior model.
- This tests the fixed posterior-predictive-greedy continuation policy after a forced root action. It is not Bayes-optimal full-episode regret or arbitrary-policy calibration.

## Reproducibility

Run:

```bash
python scripts/run_statistical_calibration.py
```

The script writes JSON results, predictive metric CSV, reliability-bin CSV, and the human-readable report. Seed and design parameters are in `configs/phase4/statistical_calibration.yaml`.

## Interpretation guardrails

Calibration is always conditional on the data-generating process and target. Strong prior-predictive calibration under a correctly specified stationary model does not establish robustness to misspecified priors, nonstationarity, adversarial opponents, or adaptive policies. ECE depends on binning. Discrete return intervals can be conservative. P2 EVPI reference is numerical. No novelty or controller-performance claim follows from this phase.
