# P7 Shift Handling — Development Validation Report

**Run ID:** `AETHER-P7-SHIFT-DEV-2026-11-29-001`  
**Date:** 2026-11-29  
**Seed role:** development_only  
**Master plan:** unchanged; SHA-256 `c87ccd47477780c52edd32743353b5bfef6605b5ff6a04ac49ef70dbf0a3e9e6`

## Scope and protocol

The required P7 recovery time is measured from each shift onset using the explicit post-degradation return-to-band rule below.

This is a development-only P7 study. It compares no forgetting, fixed exponential-forgetting factors 0.90/0.97/0.99, row-wise categorical BOCPD (hazard 1/40), and an oracle-known-shift reset diagnostic. The Arena-N action-conditioned response model and payoff table are used unchanged. Each decision uses 15% common-random-number exploration; only the selected action's response is observed. Regret is normalized by the Arena-N payoff range (7). All methods share per-seed exploration and outcome random numbers.

Four regimes are evaluated: abrupt full-model shift (aggressive→evasive at tick 60), abrupt single-context-row shift (row 1 only), gradual full-model drift (aggressive→evasive over ticks 50–100), and scheduled full-model changes (defensive→aggressive at 45; aggressive→evasive at 90). Oracle reset is given the onset schedule; it is a privileged-information reference, not a theoretical performance bound or an executable competitor.

The run uses 40 paired development seeds per regime, horizon 150, and 5000 seed-bootstrap replicates. No P8/P9 test seeds were accessed.

Recovery is measured only after a post-onset degradation above the 0.05 normalized-regret band: the delay is to the first run of 10 consecutive rolling 10-decision windows back inside the band. If no degradation occurs, this is reported separately as no_degradation; if the band is not regained, recovery is censored. Post-shift cumulative regret covers the first 40 decisions after each onset. BOCPD alarm threshold is posterior changepoint probability ≥0.25. False alarms are counted before the first shift.

## Aggregate results

### abrupt_full_model

| Method | Mean cumulative normalized regret (95% CI) | Paired Δ vs no forgetting (95% CI) | Median recovery delay among recovered (ticks) | Recovered | No degradation | Not recovered | BOCPD detection success / delay | Mean event-wise max CP probability | False-alarm rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bocpd_hazard_1_over_40 | 19.4243 [17.4056, 21.5026] | -13.5021 [-15.5614, -11.5031] | 29.0 | 95.0% | 0.0% | 5.0% | 0.0% / none | 0.094 | 0.000 |
| forgetting_0.90 | 18.4869 [17.0430, 19.8860] | -14.4396 [-16.6082, -12.3126] | 26.5 | 100.0% | 0.0% | 0.0% | — | — | — |
| forgetting_0.97 | 22.2796 [20.7872, 23.7650] | -10.6469 [-12.2163, -9.0664] | 37.0 | 97.5% | 0.0% | 2.5% | — | — | — |
| forgetting_0.99 | 27.1787 [25.7372, 28.6723] | -5.7478 [-6.9087, -4.5604] | 49.0 | 87.5% | 0.0% | 12.5% | — | — | — |
| no_forgetting | 32.9264 [31.2034, 34.5710] | — | 66.0 | 47.5% | 0.0% | 52.5% | — | — | — |
| oracle_known_shift_reset | 17.6589 [15.7454, 19.5536] | -15.2675 [-17.4183, -13.1488] | 35.0 | 92.5% | 0.0% | 7.5% | — | — | — |

### abrupt_single_context

| Method | Mean cumulative normalized regret (95% CI) | Paired Δ vs no forgetting (95% CI) | Median recovery delay among recovered (ticks) | Recovered | No degradation | Not recovered | BOCPD detection success / delay | Mean event-wise max CP probability | False-alarm rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bocpd_hazard_1_over_40 | 16.0021 [14.4960, 17.3191] | -5.7850 [-8.3234, -3.4311] | 23.0 | 92.5% | 2.5% | 5.0% | 0.0% / none | 0.111 | 0.000 |
| forgetting_0.90 | 17.4820 [16.1381, 18.7453] | -4.3051 [-6.3782, -2.4508] | 25.0 | 92.5% | 0.0% | 7.5% | — | — | — |
| forgetting_0.97 | 18.0266 [17.1929, 18.7782] | -3.7604 [-5.6248, -2.0226] | 29.0 | 92.5% | 0.0% | 7.5% | — | — | — |
| forgetting_0.99 | 19.5106 [18.9689, 20.0423] | -2.2764 [-3.4658, -1.2434] | 38.0 | 92.5% | 0.0% | 7.5% | — | — | — |
| no_forgetting | 21.7871 [20.6101, 23.1464] | — | 40.5 | 85.0% | 0.0% | 15.0% | — | — | — |
| oracle_known_shift_reset | 15.5596 [13.9675, 17.0990] | -6.2275 [-8.9325, -3.8298] | 27.5 | 90.0% | 2.5% | 7.5% | — | — | — |

### gradual_full_model

| Method | Mean cumulative normalized regret (95% CI) | Paired Δ vs no forgetting (95% CI) | Median recovery delay among recovered (ticks) | Recovered | No degradation | Not recovered | BOCPD detection success / delay | Mean event-wise max CP probability | False-alarm rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bocpd_hazard_1_over_40 | 18.6965 [16.7220, 20.6574] | -12.4365 [-14.4327, -10.4227] | 51.5 | 95.0% | 0.0% | 5.0% | 0.0% / none | 0.109 | 0.000 |
| forgetting_0.90 | 17.0974 [15.5843, 18.5391] | -14.0356 [-15.8674, -12.2090] | 40.5 | 100.0% | 0.0% | 0.0% | — | — | — |
| forgetting_0.97 | 20.0109 [18.4404, 21.5334] | -11.1221 [-12.7185, -9.5263] | 59.5 | 95.0% | 0.0% | 5.0% | — | — | — |
| forgetting_0.99 | 25.6786 [24.2821, 27.0862] | -5.4544 [-6.6771, -4.2226] | 65.5 | 75.0% | 0.0% | 25.0% | — | — | — |
| no_forgetting | 31.1330 [30.0002, 32.1999] | — | 18.0 | 47.5% | 0.0% | 52.5% | — | — | — |
| oracle_known_shift_reset | 23.8041 [21.6477, 25.9125] | -7.3289 [-9.2406, -5.3646] | 56.0 | 77.5% | 0.0% | 22.5% | — | — | — |

### scheduled_full_model

| Method | Mean cumulative normalized regret (95% CI) | Paired Δ vs no forgetting (95% CI) | Median recovery delay among recovered (ticks) | Recovered | No degradation | Not recovered | BOCPD detection success / delay | Mean event-wise max CP probability | False-alarm rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bocpd_hazard_1_over_40 | 21.2858 [19.2490, 23.5324] | -10.5540 [-12.4175, -8.6038] | 19.5 | 57.5% | 0.0% | 42.5% | 0.0% / none | 0.097 | 0.000 |
| forgetting_0.90 | 20.3549 [18.9959, 21.6147] | -11.4849 [-13.0765, -9.9934] | 20.0 | 56.2% | 0.0% | 43.8% | — | — | — |
| forgetting_0.97 | 25.0707 [23.8280, 26.2891] | -6.7691 [-7.9068, -5.7084] | 29.5 | 52.5% | 0.0% | 47.5% | — | — | — |
| forgetting_0.99 | 29.6868 [28.0997, 31.3080] | -2.1530 [-3.1836, -1.0282] | 32.0 | 36.2% | 0.0% | 63.7% | — | — | — |
| no_forgetting | 31.8398 [30.4793, 33.2002] | — | 32.0 | 36.2% | 0.0% | 63.7% | — | — | — |
| oracle_known_shift_reset | 17.9919 [16.8089, 19.1720] | -13.8479 [-15.3544, -12.3574] | 25.0 | 50.0% | 1.2% | 48.8% | — | — | — |

## PROBE persistence ablation

P7 ablation scales the P6 H_eff multiplier by clipped (1 - max row BOCPD changepoint posterior); the P6 rule itself is unchanged.
Captured 20 matched posterior snapshots from uniform random action-context sampling; the route changed in 0 snapshots. The full snapshot-level record is in the JSON. This is an offline routing sensitivity check, not a closed-loop reward comparison.

## Interpretation and limitations

- The oracle-known-shift method is given the shift schedule. It is a privileged-information reference, not a theoretical performance bound or a deployable baseline.
- Fixed forgetting is a predeclared sweep, not a universally optimal decay rate. A best-performing λ selected on these development seeds cannot be reported as confirmatory evidence.
- BOCPD is row-wise: each action-conditioned response row has its own run-length posterior. A change is detectable only when the affected row is sampled; action selection and exploration therefore affect detection delay.
- The gradual regime has no single instantaneous change point. Its detection delay is referenced to drift onset, so it is not directly equivalent to abrupt-shift delay.
- Recovery can be censored when the threshold is not reached within the finite horizon; no-degradation and not-recovered cases are separated from successful recovery. The reported median recovery delay is conditional on events classified as recovered. Recovery medians and status fractions are descriptive point estimates without bootstrap confidence intervals; paired 95% intervals are reported for cumulative normalized regret. If recovery becomes a confirmatory endpoint, P8 must freeze its inferential procedure.
- In this run, BOCPD never crossed the predeclared 0.25 alarm threshold in any of the four regimes (0/40, 0/40, 0/40 and 0/80 shift events, respectively); mean maximum post-shift changepoint probabilities remained about 0.09–0.11. This is a negative detection result, not evidence that BOCPD detects these shifts well.
- PROBE persistence adjustment is an ablation of H_eff only. It does not alter the frozen P6 rule or establish improved reward, sample efficiency, or equal-compute performance.
- The study uses the synthetic Arena-N abstraction; it does not establish external-game generalization. P8 preregistration and P9 untouched test seeds remain required.

## Reproducibility

Configuration: `configs/phase7/shift_validation.yaml` (SHA-256 `15bc477a2505bae46b7ab297220c7c8269ffece2f48f4012a680bfc4f16f26ec`).
Seed manifest: `results/phase7/P7_SHIFT_VALIDATION_SEED_MANIFEST.json` (SHA-256 `c55a8ae3da25e1b72fe7a9e818f6eb54ce1f65146ff39957328101cd884e8141`).
Raw per-seed, per-method, per-regime time series and shift-event records are stored in `results/phase7/P7_SHIFT_VALIDATION_RESULTS.json`.

## Gate disposition

**P7 development measurement gate: MET.** The required recovery-time measure is implemented and reported for every method and shift event, with censored recovery represented explicitly. The forgetting sweep, optional BOCPD ablation, multiple shift schedules, and PROBE-persistence sensitivity are executed. This is not a P8 freeze or P9 confirmatory result.
