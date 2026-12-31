# AETHER v6.51 — Independent Review Readiness and Red-Team Design Audit

**Date:** 3 December 2026  
**Classification:** development-only source/design audit. No new worlds, UCT searches, evaluation episodes, confirmatory seeds, or gate promotions.

## 1. Decision

v6.51 converts the v6.50 design proposal into a reviewer-ready package and performs an internal red-team audit against the actual v6.49 source and result artifacts. It does **not** substitute for an independent human review.

**Decision:** the study remains on hold before fresh-world development or confirmatory seed generation. The v6.50 design direction is substantially improved, but several implementation-level decisions must be explicit before a preregistration can be frozen.

## 2. Inputs inspected

The audit used the v6.50 full integrated workspace and directly inspected:

- `experiments/uct_realized_return_external_outcome_v649.py`;
- `results/dev/uct_realized_return_external_outcome_v6_49.json`;
- `results/dev/uct_realized_return_external_outcome_v6_49_128ep_pilot.json`;
- `docs/UCT_Realized_Return_External_Outcome_Audit_v6_49.md`;
- `docs/Independent_Predictive_Value_Study_Design_Audit_v6_50.md`;
- `STATE.md`, `Master_Plan_v6.md`, and the v6.50 gate addendum.

The v6.50 workspace and package manifests were checked before modification: 3,387/3,387 workspace files and 1,480/1,480 package files matched their SHA-256 and size entries. The source ZIP passed CRC integrity validation.

## 3. Reconstructed v6.49 facts

| Item | Verified value |
|---|---:|
| Candidate policy maps | 36,864 |
| Run-level records | 9,216 |
| Worlds per depth × reward stratum | 96 |
| UCT replicas per world × coefficient | 8 |
| Candidate leaves per run | 4 |
| Conditions | 12 |
| Evaluation episodes per candidate policy in final result | 512 |
| Total policy-evaluation episodes | 18,874,368 |
| Distinct evaluation RNG streams | 1,536 |
| Search/evaluation seed overlap | 0 |
| Macro relative RMSE reduction | 1.1189949% |
| Conditional fitted-CV world-bootstrap interval | [0.32384%, 1.94934%] |
| Conditions with positive point estimate | 9/12 |
| Conditions with negative point estimate | 3/12 |

The separate 128-episode pilot reports 4,718,592 policy-evaluation episodes and materially larger evaluation-SE/outcome-SD ratios in Uniform conditions. The final 512-episode result reports ratios around 0.195–0.280 in Uniform cells and around 0.020–0.025 in correlated-Gaussian cells.

These are development-only results on reused v6.44 worlds and frozen policies. The interval is conditional on fitted grouped-CV models; it is not a confirmatory interval for the full learning procedure.

## 4. Internal red-team findings

### RT-01 — Bootstrap duplicate-world leakage must be prohibited

v6.50 says to resample independent worlds, reconstruct grouped folds, and refit each fold model inside every outer bootstrap replicate. It does not explicitly state how bootstrap duplicates of the same original world are assigned to folds.

**Required rule:** all copies of one original world ID in a bootstrap replicate must be assigned to the same fold. Otherwise an identical world can occur in training and test through duplicated bootstrap copies, invalidating the out-of-world prediction estimate. The bootstrap implementation must preserve a source-world cluster ID distinct from the bootstrap draw-row ID.

### RT-02 — Evaluation Monte Carlo uncertainty needs paired episode-level data

The v6.49 JSON retains per-run means and standard errors, but not the episode-level reward draws needed to reconstruct the common-random-number covariance across candidate policies. Marginal standard errors alone are insufficient to reproduce paired evaluation-noise uncertainty or a nested episode bootstrap.

**Required rule:** the fresh development/confirmatory pipeline must persist episode-level terminal rewards (or an independently validated sufficient-statistic representation including the required paired covariance) keyed by world, candidate context, policy/replicate, coefficient, and evaluation episode ID. When resampling evaluation episodes, the same episode indices must be used across policy maps sharing common random numbers. Do not independently resample paired policies.

### RT-03 — The context-level analysis is not yet fully operationalized

v6.50 recommends candidate-leaf-level outcomes and a context-standardized primary estimand, but does not fully specify whether models are fit separately by context or pooled with context terms/interactions.

**Review candidate:** fit the same predeclared baseline and extended model separately for each of the four candidate contexts within each of the 12 depth × reward × exploration cells. This produces 48 context-cell paired prediction comparisons. Within each of the 12 cells, average the four context-specific relative RMSE reductions with equal weights; then average the 12 cell aggregates with equal weights. This is a benchmark-standardized estimand only—not a deployment-weighted value claim. The reviewer may reject this candidate, but the choice must be frozen before new data.

### RT-04 — The operational cost estimand needs a concrete comparator

The disagreement feature for one run is built from one UCT run and seven peer runs. v6.49 reports per-run mean search wall time, not a complete acquisition-cost comparison for the eight-run peer set.

**Required rule:** separately record (a) aggregate CPU time across all eight searches, (b) elapsed wall-clock time under the declared parallelism/scheduling arrangement, (c) coordination and feature-aggregation time, (d) peak memory, and (e) deadline misses. Compare against a predeclared equal-resource comparator. Do not treat the sum of serial per-run wall times as parallel elapsed latency, or vice versa. The conditional diagnostic estimand and the operational-value estimand must remain distinct.

### RT-05 — Monte Carlo precision target must be evaluated at the leaf/context level

The v6.49 precision ratio is computed on a run-level four-leaf average. A future leaf-level primary analysis can have different variance and different cross-policy covariance. The v6.50 rough 15.6k-episode calculation is a planning approximation, not a transferable fixed sample size.

**Required rule:** use a separate, disjoint fresh-development pilot to estimate context-specific evaluation variance and paired covariance. Choose a fixed episode count using a conservative predeclared rule for every primary context/condition stratum. Lock the count before the analysis dataset is collected. If cost is infeasible, independently validate a measurement-error model before confirmatory use. No outcome-dependent optional stopping.

### RT-06 — Primary estimand and multiplicity must match the analysis hierarchy

A context-standardized macro estimand and 48 context-cell secondary estimates create different inferential families. The v6.50 document correctly leaves the multiplicity procedure for review, but the final protocol must specify exactly which claims are confirmatory and which are descriptive.

**Required rule:** one primary aggregate estimand and one primary test/interval procedure. Define the 12 cell aggregates and 48 context-cell estimates as secondary unless the reviewer explicitly chooses another hierarchy. Predeclare Holm or another justified family-wise procedure for any family of confirmatory secondary contrasts. Do not switch between macro and cell-wise success after outcomes are seen.

### RT-07 — Cross-validation model fitting must be fully deterministic and nested

The v6.49 model is OLS with training-fold standardization. v6.50 proposes refitting inside the bootstrap, but model selection and fold assignment details remain open.

**Required rule:** freeze the feature list, model class, transformations, missing-data handling, fold count, fold assignment algorithm, random seeds, and numerical solver. Any model/feature selection must occur inside a nested grouped-CV loop and be included in the bootstrap refit. All records from one source world—including all replicates and contexts—must remain in one outer fold.

### RT-08 — Prediction is not intervention benefit

Even a successful fresh-world predictive test only establishes out-of-world predictive increment under the defined benchmark. It does not establish that using disagreement to allocate computation improves reward.

**Required rule:** keep the operational/causal claim out of the primary predictive study. A causal claim requires a separately preregistered randomized intervention with matched information, compute, latency, and tuning budgets.

## 5. Review-candidate primary analysis specification

The following is a concrete candidate for independent review, not a frozen protocol:

1. **Unit:** one UCT search replicate × one candidate leaf/context × one world × one exploration coefficient.
2. **Outcome:** the estimated mean terminal reward from fixed-policy evaluation; retain the raw episode reward draws and their common-random-number pairing.
3. **Baseline predictors:** leaf-specific tree-node count, search wall time, and visited-state coverage, preserving v6.49 continuity.
4. **Extended predictors:** the same baseline plus leaf-specific leave-one-run-out peer disagreement computed against the other seven UCT replicas on the pairwise common-visited state support.
5. **Model:** OLS with training-fold-only standardization, fixed intercept, fixed features, and no post-hoc model selection, unless independent review requires a different fixed model.
6. **Validation:** five-fold grouped-by-source-world cross-validation; all replicates and all four contexts from a source world stay in one fold.
7. **Context handling:** separate model comparison for each of four contexts in each of 12 frozen condition cells; equal context weights within cell and equal cell weights for the benchmark macro estimand.
8. **Primary statistic:** macro-average relative held-out RMSE reduction. Also report absolute RMSE difference, MAE, calibration/residual diagnostics, all 12 cell aggregates, and all 48 context-cell results.
9. **Uncertainty:** outer source-world cluster bootstrap with fold reconstruction and full model refitting; duplicate copies of one source world stay in one fold. Add a paired within-world evaluation-episode resampling layer (or validated measurement-error model) using common episode indices across paired policies.
10. **Cost:** report conditional diagnostic prediction separately from cost-adjusted operational value. The latter requires a fixed equal-resource comparator and a predeclared objective.

The reviewer may reject or amend any item before registration. No item becomes confirmatory merely because it appears here.

## 6. Review questions and blocking decisions

The reviewer must explicitly decide:

1. Is the candidate context/leaf the appropriate unit, and is equal context weighting defensible as a benchmark estimand?
2. Should four context-specific models be fit separately, or should a pooled model with predeclared context effects be used?
3. Is leave-one-run-out disagreement on common-visited support the right feature, and how should zero/low common support be handled without selective exclusion?
4. Are baseline predictors comparable and available under the same information/compute budget?
5. Is OLS an acceptable fixed model, or is another model class required before the study?
6. Is the nested world-bootstrap plus paired episode-resampling scheme valid for the target uncertainty?
7. What practical effect threshold makes the predictive increment scientifically meaningful?
8. What fixed evaluation-episode count meets precision requirements in every context/condition stratum?
9. What equal-resource comparator and cost-sensitive objective are appropriate for operational value?
10. Which hypotheses are confirmatory, and what multiplicity family/procedure applies?
11. What fresh-development sample size is needed for power and interval coverage under plausible heterogeneity?
12. What evidence is required to pass G0 and authorize fresh development and, later, G6 freeze?

## 7. Review package contents and response protocol

- `docs/review/AETHER_v6_51_Independent_Review_Packet.md` — concise reviewer brief, proposed specification, and decision form.
- `docs/review/AETHER_v6_51_Reviewer_Response_Template.md` — structured accept/revise/reject form and blocking-comment tracker.
- `docs/review/AETHER_v6_51_Internal_Red_Team_Findings.md` — standalone issue register.

A qualified independent reviewer must be selected by the research team. The reviewer should not be represented as independent if they authored or materially developed the audited analysis. Record reviewer qualifications, conflicts, date, version/hash reviewed, comments, and resolution evidence. The team must not mark G0 closed until a written review and documented resolution are present.

## 8. Execution restrictions and gate status

- No new latent worlds, UCT searches, evaluation episodes, or seed manifests were generated.
- No confirmatory seeds or confirmatory runs were authorized.
- No v6.44–v6.49 raw results or historical evidence were modified.
- No exploration coefficient was changed or selected.
- No gate was promoted.

Gate state remains: G0 OPEN (independent human review outstanding); G1 NOT PASSED; G2 OPEN/incomplete; G3 OPEN/not demonstrated; G4 OPEN/NOT PASSED; G5 OPEN/incomplete; G6 NOT FROZEN.

**Next permitted action:** obtain and record independent human review. Resolve all blocking comments, amend the candidate protocol with versioned rationale, and only then consider a fresh-development design. Confirmatory seed generation remains prohibited until the master-plan gate conditions and G6 freeze requirements are satisfied.
