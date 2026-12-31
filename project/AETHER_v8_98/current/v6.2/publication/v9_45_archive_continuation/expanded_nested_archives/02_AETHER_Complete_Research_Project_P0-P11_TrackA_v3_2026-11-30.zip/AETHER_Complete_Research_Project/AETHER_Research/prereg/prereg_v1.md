# TRIAGE confirmatory pre-registration v1.0 — FROZEN CANDIDATE

**Freeze run ID:** `AETHER-P8-PREREG-FREEZE-2026-11-29-001`  
**Date:** 29 November 2026  
**Master plan SHA-256:** `c87ccd47477780c52edd32743353b5bfef6605b5ff6a04ac49ef70dbf0a3e9e6`  
**Seed manifest SHA-256:** `63ef20190bb509fad4ba8c4b4cf5ca28ddbd8e60cccbe14814749578456d1589`  
**Seed role:** confirmatory test only.

This document operationalizes the master plan's E1–E7 labels, which were referenced but not individually defined there. It supplements the frozen master plan and does not edit it. The P9 tests begin only after the Git tag `prereg-freeze` is created.

## Frozen estimands and decision thresholds

- Normalized Arena-N regret is raw regret divided by payoff range **7**. T1 regret is divided by its payoff range **2**.
- H2 non-inferiority margin: `delta = 0.02` normalized Arena-N regret units.
- H4 T1 exact-DP proximity margin: `epsilon = 0.02` normalized T1 regret units.
- H1 EVPI estimator tolerance: RMSE no greater than **0.01 normalized T1 payoff-range units**, evaluated against a 2,000,000-draw numerical reference with its Monte Carlo standard error reported. This is a finite-sample operational tolerance, not an analytic ground truth.
- H5 success threshold: held-out regime Spearman `rho >= 0.60`, using quality-qualified compute savings as defined below.
- P5 precision qualification remains distinct: absolute 95% paired CI half-width <=0.01 normalized Arena-N regret; the 0.02 non-inferiority margin is not a precision target.

## E1–E7 mapping and frozen analysis

| Experiment | Hypothesis / question | Frozen design and primary analysis |
|---|---|---|
| E1 | H1, RQ1 | T1 one-step fixed-continuation estimator; M=(4, 8, 16, 32, 64), rollouts/model=(8, 32, 128), 30 replicates/cell, CRN on/off paired by seed. Report EVPI bias/RMSE, R_comp vs rollout budget, Qbar error, covariance. H1 tolerance is the threshold above. |
| E2 | H2, RQ2 | P4 THINK vs B3 high-budget reference (512 sims/decision), B4 Sequential Halving, B5 KG-only, B6 entropy threshold, B7 LUCB stop. Two held-out test-only policies, 30 paired episodes/policy, 6 decisions/episode, THINK/baseline budget 48. Primary H2 test is one-sided 95% paired-bootstrap upper bound for THINK minus high-budget normalized regret <= delta; simulation counts vs B4/B5/B6 reported separately. |
| E3 | H3, RQ3 | P5 global heap vs equal split, entropy-proportional, round robin and per-agent adaptive, equal total simulation budget; N=(4, 16, 64, 256); 117 paired seeds at N=4/16/64 and 40 at N=256; 30 epochs/run. Report N-by-baseline paired CIs/Wilcoxon/Holm and bootstrap slope of global-minus-equal normalized regret vs log2(N). Separate 0.5s-per-method-seed equal-wall-clock study (30 seeds/N); allocator-call timing only. |
| E4 | H4, RQ4 | T1: 64 paired episodes, horizon 6, exact Bayes DP, ACT, one-step IDS, B8 and PROBE H_eff scales (0, 0.5, 1, 2, 4); primary PROBE H_eff=1 comparison to ACT and exact DP with epsilon. Arena-N: 30 paired multi-agent episodes, 30 independent calibration sessions/policy, four-agent held-out policy mix, hard deadline retained. B8 exact-DP state-grid calibration and ESS stress reported. |
| E5 | H5, RQ5 | 240 frozen synthetic regimes: 120 train/dev regimes using two policies and 120 held-out regimes using two unseen policies; vary entropy mixture, context aliasing, shift/no-shift and state stratum. Each held-out regime has 30 independent evaluation replicates; train/dev regimes have 10 descriptive replicates. Pilot CRR is estimated only from separate calibration observations. The train/dev correlation is descriptive and cannot alter the frozen H5 threshold. Primary outcome is Spearman between pilot CRR and *quality-qualified compute-savings fraction*: simulation fraction saved by THINK vs fixed-budget B3, set to zero for a replicate when THINK regret exceeds B3 regret by delta. Bootstrap by regime. |
| E6 | P7 shift gate / H4 support | Four frozen shift regimes; 40 paired seeds/regime; 150 decisions; compare no forgetting, lambda=(0.9, 0.97, 0.99), row-wise BOCPD hazard 1/40, and privileged oracle-known-shift reset diagnostic. Recovery: 0.05 normalized-regret band, 10-decision rolling window, 10 consecutive windows; seed-cluster bootstrap CIs for recovery statuses/delay; paired regret CIs and Holm correction. |
| E7 | Section 8 sensitivity and ablations | Posterior model count M=(4, 8, 16, 32, 64), 30 replicates per held-out policy, paired seeds across M. The complete ablation evidence map links CRN/split-sample (E1), no-decomposition (E2), no-PROBE (E4), no-global-allocation (E3), forgetting/H_eff (E4/E6), and context misspecification (E5). No cross-experiment pooling. |

## Splits, seeds, and exclusions

- Test-only policies `test_switchback` and `test_state_aware` were not present in P0–P7 development policy libraries. E5 uses `test_sparse_counter` and `test_guarded_reactive` only for train/dev regime construction; held-out H5 regimes use the two test-only policies above. E3 tests all four newly introduced policies as a separate experiment.
- Sessions/episodes, not frames or time steps, are the resampling units. Pair methods by the frozen scenario seed. E1 CRN on/off and rollout-budget conditions reuse the same posterior model sample seed.
- Test seed streams are generated independently per experiment and stored in `prereg/seed_manifest_test.json`. No development seed is reused. The initial candidate family with entropy `2026112901` was retired after reduced smoke tests touched its roots; none of those roots appear in this frozen manifest. The final test family uses entropy `2026112917` and was not used in any dry run.
- No outcome-based exclusions, trimming, or replacement seeds. A failed run remains a failed run and its seed is not rerun. Only a documented infrastructure failure before the experiment process starts may be classified as not started; it is not replaced by a new seed.
- Configurations, code, environment lock, and seed manifest are hashed. Every P9 result stores a run ID and source/config hashes.

## Statistical procedures

- H1: mean signed error, RMSE, paired/bootstrap intervals; report numerical-reference Monte Carlo error.
- H2: paired episode bootstrap, one-sided 95% upper confidence bound for the non-inferiority contrast; no plain t-test substitution.
- H3: paired seed bootstrap, Wilcoxon signed-rank where appropriate, Holm correction across N-by-baseline comparisons; bootstrap slope across N. Equal-simulation and equal-wall-clock are separate.
- H4: paired episode bootstrap against exact T1 DP; primary probe-vs-ACT comparison and epsilon bound; Arena-N event-normalized and served-decision-normalized outcomes accompany total reward.
- H5: Spearman on held-out regimes only, regime bootstrap CI; no test-set model fitting or threshold tuning.
- E6: paired seed bootstrap and Wilcoxon with Holm correction across the predeclared method-by-regime family; recovery intervals cluster by seed.
- E7: report all M levels and linked ablations; these are secondary sensitivity analyses and cannot rescue a failed primary hypothesis.

## Freeze integrity

The master plan remains byte-identical. This preregistration, all P9 configs, seed lists, code, and runtime lock are included in the P8 freeze commit. P9 begins only after the commit and tag `prereg-freeze` exist. The frozen seed manifest is immutable; test-seed use is logged in a separate post-run ledger.
