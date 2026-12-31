# AETHER v6.61 — VOC rollout likelihood and adaptive-sequence audit

**Classification:** source-level/statistical audit and diagnostic tooling only  
**Date:** 2026-12-03  
**Gate:** G4 remains OPEN / NOT PASSED

## 1. Question audited

The v6.26 calibration script compares persistent-UCT rollout-return averages with exact dynamic-programming `Q*` for one depth-3 development environment, eight sampler seeds, and 2,000 ordered samples per seed. The checked-in result contains replicate summaries, not the ordered per-sample sequences.

The result is useful evidence of a mismatch risk, but it does not identify a Gaussian likelihood variance or a calibrated observation model.

## 2. Reanalysis of retained v6.26 summaries

Using only the eight stored replicate means:

- exact `Q*`: 0.4651710271;
- mean of the eight rollout means: 0.4589701914;
- average deviation from `Q*`: -0.0062008357;
- between-seed SD of replicate means: 0.0032394984;
- between-seed SE of the eight replicate means: 0.0011453357;
- 7 of 8 replicate means are below `Q*`;
- mean within-replicate sample variance: 0.0573648426;
- terminal arm observation-noise variance: 0.0025.

These calculations are descriptive. The between-seed SE describes variation across the eight independently seeded persistent-sampler runs at this fixed environment and sample count; it is not a valid within-sequence IID SE and is not a confidence interval for a universal rollout bias.

The rollout variance is over twenty times the terminal observation-noise variance. It contains transition and policy-induced variability and cannot be substituted for terminal observation-noise variance without a likelihood derivation.

## 3. Critical estimand distinction

The sampler returns complete returns from an evolving persistent UCT search procedure. At finite simulation counts, its action choices and rollout closure need not implement the optimal continuation policy. Therefore

`mean(persistent_uct_rollout_returns) - Q*`

is a **deviation from optimal Q***, not an identified pure Monte Carlo bias. It combines at least:

1. finite-search / policy-approximation gap relative to optimal continuation;
2. stochastic transition and reward variation;
3. time-varying policy induced by persistent tree growth;
4. finite-sequence Monte Carlo error.

A likelihood update centered on `Q*` with a variance borrowed from terminal observation noise is not justified by the existing evidence. A likelihood update centered on an evolving policy's return distribution is also not a stationary Gaussian observation unless separately established.

## 4. v6.61 implementation

Added `src/aether_v6/rollout_sequence_diagnostics_v661.py` for future ordered raw sequences. It reports:

- sample mean, variance, MSE and deviation from exact `Q*`;
- naive IID-form SE, explicitly descriptive only;
- Newey–West/Bartlett long-run SE sensitivity;
- sample autocorrelation;
- non-overlapping batch means and batch-means SE sensitivity;
- first-half/second-half mean difference and linear time slope.

Every result is marked `UNRESOLVED_ADAPTIVE_SEQUENCE`. HAC and batch-means calculations are sensitivity diagnostics, not proof of stationarity or calibrated coverage. The function requires the actual ordered observations; it cannot be applied to the stored v6.26 summary-only JSON.

## 5. What remains unresolved

- No raw per-sample v6.26 sequence is retained; autocorrelation, HAC, batch-means and within-run drift cannot be retrospectively calculated.
- The eight-seed summary is only one small development instance and does not cover the depth-7 / 128-arm setting.
- No fixed-policy evaluation has separated continuation-policy approximation from sampling noise.
- No likelihood model has been validated for mean calibration, variance calibration, interval coverage, or sequential optional stopping.
- No static/dynamic VOC paper-scale reproduction or matched-computation result is established.

## 6. Required next design before any new calibration data

A future approved development calibration should preserve every ordered rollout return with sampler seed, environment seed, candidate state-action, cumulative tree simulations, tree size, transition/reward provenance and time index. It should include:

1. a fixed continuation-policy reference (to isolate sampling variability under a stationary policy);
2. a persistent-UCT arm (to measure adaptation and policy-improvement effects);
3. exact `Q*` as an optimality reference, not assumed observation mean;
4. depth/branching regimes including the target benchmark;
5. predeclared block sizes / dependence diagnostics and held-out calibration checks;
6. separate assessment of mean error, predictive variance, interval coverage and decision-ranking error.

No exploration coefficient is selected or changed in this increment. No new worlds, UCT searches, evaluation episodes, seeds or experiments were run.

## 7. Validation

The new utility is tested only on deterministic synthetic sequences, including an AR(1) dependence fixture and validation failures. This validates the diagnostic code, not the AETHER rollout likelihood model. Full integrated test suite remains NOT RUN / NOT VERIFIED.

## Gate decision

**G4 remains OPEN / NOT PASSED.** v6.61 improves the auditability of future ordered rollout data and clarifies the estimand mismatch. It does not close VOC rollout calibration or canonical baseline fidelity.
