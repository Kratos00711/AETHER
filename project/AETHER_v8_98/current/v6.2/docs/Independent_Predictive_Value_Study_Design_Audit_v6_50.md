# AETHER v6.50 — Independent Predictive-Value Study Design Audit

**Date:** 3 December 2026  
**Classification:** development-only protocol-design audit. No new worlds, UCT searches, evaluation episodes, confirmatory seeds, or gate promotions were generated.

## 1. Purpose and decision

v6.49 found a modest, heterogeneous predictive lift when adding leave-one-run-out peer policy disagreement to a baseline model for realized terminal reward. That result reused v6.44 worlds and policies, equally averaged four candidate state-action leaves, omitted the full eight-replica acquisition cost, retained material evaluation Monte Carlo error in Uniform conditions, and used bootstrap intervals conditional on fitted cross-validation models.

The next defensible step is therefore a protocol-design audit, not another positive-result search. This document resolves what can be resolved from the existing source and identifies decisions that require independent statistical review before any confirmatory protocol or seed generation.

**Decision:** v6.49 is hypothesis-generating only. A fresh-world confirmatory study is not authorized. v6.50 proposes a reviewable design; it does not pass G0–G6.

## 2. Source-level reconstruction of the v6.49 estimand

Each run contains four candidate state-action leaves:
`('0', LEFT)`, `('0', RIGHT)`, `('1', LEFT)`, and `('1', RIGHT)`.

For each leaf, v6.49 evaluates a frozen first action followed by its extracted continuation policy. It then averages the four leaf-level sample mean rewards with equal weights to create one run-level outcome. Peer disagreement is likewise averaged over the four leaves. The resulting regression unit is a run, not a single deployed root decision.

This is a valid descriptive summary of the four evaluated candidate policies under an equal-leaf target distribution. It is not automatically the expected return of a deployed policy: the four leaves are alternative state-action contexts, and the code does not establish that they occur with equal probability under a target deployment distribution.

The v6.50 protocol must not silently reinterpret that equal-weighted score as a deployment-value estimand.

## 3. Proposed outcome architecture

### 3.1 Primary analysis unit

Retain candidate-leaf-level outcomes rather than collapsing the four leaves before modelling. Each record should identify:

- world;
- depth and reward-model stratum;
- exploration coefficient;
- search replicate;
- candidate context (prefix and first action);
- realized-return estimate and its evaluation variance;
- leaf-specific peer disagreement;
- leaf-specific search diagnostics;
- total cost required to produce the full peer set.

All four contexts remain observed within each run. Dependence is handled by clustering at the independent-world level, with run and leaf identifiers retained. The same world must never be split across training and test folds.

### 3.2 Primary estimand — context-stratified predictive improvement

Do not create a single pooled deployment claim unless an external target distribution over candidate contexts is specified before data collection.

The recommended primary estimand is the equally weighted average of the *four predeclared context-specific* relative held-out prediction-error reductions, first computed within each depth × reward-model × exploration cell, then averaged over the 12 frozen cells. This weighting is an explicit benchmark-standardization choice, not a claim that the contexts are equally likely in deployment.

Report all four context-specific estimates and all 12 condition-specific estimates. The macro aggregate is interpretable only as performance over this fixed benchmark grid. If reviewers judge equal context weighting scientifically inappropriate, replace it before registration with an externally justified fixed context distribution; never estimate weights from confirmatory outcomes.

### 3.3 Secondary deployment-aligned estimand

If AETHER later specifies an actual decision policy that selects one root action/context, evaluate that policy directly: one policy-level trajectory distribution, one realized-return outcome, and a predeclared target-state distribution. This should be a separate study or secondary experiment. Do not derive a deployment claim from an average of counterfactual candidate leaves.

## 4. Predictor and compute-cost architecture

The current v6.49 disagreement for a run is constructed by comparing one run with seven peers. A usable disagreement value therefore requires eight UCT searches for the same world, coefficient and candidate contexts.

Two distinct questions must be reported:

1. **Conditional diagnostic question:** given that eight searches have already been paid for, does disagreement add predictive information beyond the recorded per-run diagnostics?
2. **Operational-value question:** does acquiring and using the peer set improve prediction or decision quality enough to justify the additional compute and latency?

The first is a scientific construct-validity question. It must disclose that the disagreement feature is unavailable from a single search. The second is the relevant deployment question.

For the operational analysis:
- record aggregate CPU/GPU time, wall-clock latency, memory and energy/power where measurable for all eight runs, including coordination and aggregation;
- compare against baselines under the same total compute and wall-clock budget;
- include an equal-budget alternative that spends the same resources on a stronger/single planner or repeated independent planning without using disagreement;
- report p50/p95/p99/max latency and deadline misses;
- do not divide predictive lift by cost post hoc and call it utility. Define a cost-sensitive decision objective before the study.

A predictive-regression result alone cannot establish that disagreement-guided allocation improves realized reward. A causal claim requires a randomized intervention comparing a disagreement-guided policy with a matched control.

## 5. Evaluation Monte Carlo precision

At 512 evaluation episodes per candidate policy, v6.49 reported mean evaluation-SE/run-outcome-SD ratios around 0.20–0.28 in Uniform conditions. This is too large to ignore when the observed predictive lift is small.

A provisional precision target for design planning is:
- evaluation Monte Carlo standard error no greater than 5% of the between-run outcome SD in every primary condition/context stratum;
- common random numbers across policies within the same world/context, with RNG domains independent of search;
- an independent pilot used only to estimate variance and select a fixed per-stratum episode count;
- the final evaluation stream generated independently after the episode count is locked;
- no outcome-dependent optional stopping.

Under the rough inverse-square-root approximation, a 0.276 ratio at 512 episodes would require approximately 15,600 episodes to reach 0.05 if variance and policy mix remain comparable. This is a planning approximation, not a final sample-size determination. A pilot-based fixed allocation should use conservative upper quantiles of the estimated variance and be independently reviewed. If the resulting cost is infeasible, use a validated measurement-error model and report the residual uncertainty; do not silently accept noisy labels.

## 6. Cross-validation and uncertainty

The v6.49 bootstrap resampled held-out worlds while retaining the fitted fold models. It therefore estimates test-world resampling uncertainty conditional on those fitted models, not the full uncertainty of the learning procedure.

The next protocol should use a fully specified grouped validation pipeline:
- split by independent world, never by run or leaf;
- perform all preprocessing and model fitting using training worlds only;
- keep the predictor set and model class fixed in advance, or perform any model selection inside a nested grouped-CV loop;
- in each outer bootstrap replicate, resample independent worlds within predeclared depth × reward strata, reconstruct grouped folds, refit every fold model, regenerate held-out predictions, and recompute the paired baseline-minus-extended error contrast;
- preserve pairing between baseline and extended predictions and all repeated observations from a sampled world;
- report both the world-level bootstrap interval and the distribution of condition/context effects;
- predeclare the number of bootstrap replicates and Monte Carlo error checks for interval endpoints.

A bootstrap over worlds cannot repair a non-independent world-generation process. The world-generation mechanism and seed families must themselves be independently defined.

## 7. Fresh-world development and locked-test design

Separate three data roles:

1. **Historical development:** v6.44 worlds and v6.48–v6.49 reanalyses. These are permanently development-only and must not be re-labelled as independent confirmation.
2. **Fresh development worlds:** a newly generated, disjoint family used for debugging, variance estimation, feature/model decisions, and power planning. These worlds are not confirmatory.
3. **Locked confirmatory worlds:** generated from a disjoint seed family only after G0–G5 and protocol review pass. Their outcomes remain inaccessible until the protocol, code, configuration, analysis pipeline and seed manifest are hash-frozen under G6.

No seed manifest for role 3 is created in v6.50. Any sample-size or power simulation must use fresh development worlds or a clearly labelled synthetic design simulation, not the locked test family.

## 8. Power and sample-size plan

Do not inherit the 96-world v6.44 design automatically. The outcome, context-level analysis, evaluation precision and cost accounting have changed.

Before confirmatory seed generation:
- define a smallest practically meaningful predictive improvement or decision-value improvement;
- estimate between-world variance and within-world repeated-measure correlation from fresh development worlds;
- incorporate the evaluation measurement error and the full peer-run cost;
- simulate the complete grouped-CV/refitting/cluster-bootstrap analysis under null and target alternatives;
- assess type-I error, power, interval coverage and sensitivity to heterogeneous condition effects;
- select the number of worlds and evaluation episodes using a predeclared rule;
- document stopping, exclusions, missing checkpoints and failed runs.

The v6.50 audit does not choose a numerical confirmatory world count because the target effect and deployment-relevant cost objective have not yet been independently agreed.

## 9. Hypotheses and multiplicity

Provisional hypothesis hierarchy for review:

- **H-primary (predictive):** adding leaf-specific peer disagreement improves out-of-world prediction error over a fixed baseline of search diagnostics, evaluated under the predeclared context-standardized benchmark estimand.
- **H-secondary (heterogeneity):** the predictive increment varies across depth, reward model and candidate context.
- **H-operational (cost-adjusted):** a peer-disagreement-enabled procedure improves a predeclared predictive or decision objective over an equal-compute comparator.
- **H-causal (optional separate study):** randomized use of disagreement to allocate computation improves realized decision reward over a matched control.

Only one primary estimand should drive the confirmatory decision. Condition/context contrasts are secondary and require a predeclared multiplicity procedure (for example, Holm family-wise correction or a hierarchical model with clearly stated inferential targets). The reviewer must select and justify the procedure before registration. Do not choose between macro and cell-wise claims after seeing outcomes.

## 10. Required independent review questions

The review packet should ask a statistician/methodologist to assess:

1. Whether the candidate-leaf context is the correct unit and whether the four contexts have any defensible target weighting.
2. Whether the run-level or leaf-level disagreement feature is the appropriate diagnostic.
3. Whether the baseline predictors are measured on a comparable information and compute basis.
4. Whether the eight-run peer set creates leakage, dependence or an unfair compute advantage in the predictive comparison.
5. Whether the proposed world-cluster nested bootstrap gives valid uncertainty for the full learning procedure.
6. Whether the proposed evaluation precision target is sufficient and affordable.
7. Whether the primary estimand, practical-effect threshold, sample-size method and multiplicity family are coherent.
8. Whether the design supports only prediction, or can support an operational/causal claim.

No external review has been performed by this document. G0 remains open until a qualified independent human reviewer provides a written assessment and the team resolves any blocking comments.

## 11. Gate and execution decision

- G0: OPEN — independent mathematical/statistical review outstanding.
- G1: NOT PASSED — BAMCP has not demonstrated the registered superiority over the strongest matched shallow planner.
- G2: OPEN — independent-world estimator calibration/uncertainty remains incomplete.
- G3: OPEN — learned allocator headroom/fairness remains unestablished.
- G4: OPEN / NOT PASSED — canonical baseline fidelity and equal tuning/runtime parity remain incomplete.
- G5: OPEN — integrated runtime/power and evaluation-cost feasibility remain incomplete.
- G6: NOT FROZEN — no confirmatory protocol or seed manifest.

**No confirmatory seeds, no confirmatory UCT searches, and no gate promotion are authorized by v6.50.**

## 12. Reproducibility and preservation

This increment is a documentation/design audit based on the v6.49 code, raw JSON and continuation state. It does not alter v6.44 checkpoints, v6.49 raw results, historical P0–P11, Track A, Track B v4/v5, or prior seed ledgers. The v6.49 numerical results remain unchanged.
