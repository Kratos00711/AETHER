# AETHER v6.57 — Statistical Design Decision Memo and Independent Review Pack

**Date:** 3 December 2026  
**Base:** Complete v6.56 integrated workspace  
**Classification:** protocol-design and review-readiness only; not preregistration, not independent review, and not authorization to collect data.

## Executive decision

v6.57 converts the unresolved RT-03–RT-06 issues into an explicit, auditable decision package. It proposes a conservative candidate design for review while preserving every reviewer decision as OPEN. The team cannot self-certify G0, and this memo does not close any gate.

The central separation is:

1. **Primary scientific question:** conditional out-of-world predictive increment from adding peer disagreement, given that the eight-search peer bundle has already been acquired.
2. **Operational question:** whether spending a fixed compute/latency budget on a disagreement-guided procedure improves a decision or outcome. This is a separate intervention study, not an inference from predictive regression.

This separation resolves a category error: a feature-set comparison is not an equal-resource algorithm comparison.

## 1. Candidate decision set (for independent review)

### RT-03 — Context model structure

**Candidate recommendation:** use four separate context-specific baseline/extended model comparisons within each of the 12 fixed depth × reward-model × exploration cells (48 paired comparisons). This matches the estimand's explicit context-stratified target and avoids assuming a common linear predictor relationship across distinct candidate leaves. Context-specific coefficients and residual scales may differ.

**Required sensitivity analysis:** a pooled model with predeclared context indicators and context-by-predictor interactions, using identical outer folds and training-only preprocessing. It is a sensitivity analysis, not a second opportunity to declare primary success. If the reviewer believes pooling is scientifically preferable, the primary model structure must be changed before any new development collection; do not select the structure by confirmatory performance.

**Trade-off:** separate models reduce cross-context parameter sharing and may have higher variance; pooled interaction models share some structure but impose a parameterization and can conceal context heterogeneity. The choice is an estimand/modeling decision, not a data-driven contest on locked outcomes.

**Status:** OPEN pending independent reviewer acceptance/revision.

### RT-04 — Cost and comparator

**Candidate recommendation for the predictive study:** explicitly scope the primary claim to *conditional diagnostic predictive increment given an acquired eight-search peer bundle*. Report the complete acquisition cost (aggregate CPU time, elapsed wall time under stated parallelism, coordination/aggregation time, peak memory, deadline misses, and energy if measured), but do not claim equal-resource operational superiority. A matched-resource comparator is not required to answer this narrowly scoped conditional prediction question.

**Separate operational study, if pursued:** predeclare a randomized comparison between (A) disagreement-guided allocation of a fixed additional computation budget and (B) a fixed baseline allocation policy using only baseline diagnostics. Both arms must receive the same initial information, total search/rollout budget, hardware, concurrency, deadline, and tuning budget. The operational outcome and cost-sensitive utility must be defined before intervention. The baseline allocation rule must be concretely specified and independently reviewed; it is not supplied by the current v6.49 evidence.

**Status:** conditional-study scope candidate; operational comparator remains OPEN and is not silently invented.

### RT-05 — Leaf-level Monte Carlo precision

**Candidate recommendation:** retain episode-level terminal rewards and common-random-number pairing. Use a separate fresh-development pilot, disjoint from both the final analysis worlds and locked confirmatory worlds. For every condition × context × policy/leaf stratum, estimate a conservative upper confidence bound `U_sigma` for the per-episode reward SD and a conservative lower confidence bound `S_run,L` for the between-run SD of the leaf-level outcome. A candidate fixed episode count is

`N_s = ceil((U_sigma,s / (0.05 * S_run,L,s))^2)`.

This targets the Monte Carlo SE of a policy mean at no more than 5% of the between-run SD. In addition, estimate the per-episode paired-difference SD for every prespecified paired contrast and impose the analogous 5% bound on the paired contrast's MC SE. Use the maximum required `N_s` across relevant policies/contrasts in a stratum, round up to a common fixed count, and freeze it before the analysis collection. Use common episode indices for paired policies. No optional stopping based on observed effect or interim significance.

The 5% threshold is inherited as a *provisional design target* from v6.50, not established as scientifically optimal. Reviewer must approve or replace it. If `S_run,L` is near zero, the ratio is unstable; use an absolute precision target tied to the smallest practically meaningful effect and justify it. If required episode counts are infeasible, redesign measurement or narrow the claim; do not silently relax precision.

**Status:** formula and pilot procedure proposed; numerical episode count OPEN because raw outcomes are missing and no fresh pilot is authorized.

### RT-06 — Estimand and multiplicity

**Candidate primary estimand:** for cell `c` in the 12 fixed depth × reward × exploration cells and context `k` in the four predeclared candidate leaves, let

`R_ck = (RMSE_baseline,ck - RMSE_extended,ck) / RMSE_baseline,ck`,

where both RMSEs are calculated from paired outer-fold out-of-world predictions under the same source-world folds. Define

`Theta_macro = (1/12) * sum_c [(1/4) * sum_k R_ck]`.

This is a **fixed benchmark-standardized predictive estimand only**. Equal weights encode the benchmark grid; they do not estimate real-world context prevalence or deployment value. The primary analysis is successful only if the prespecified interval/test for `Theta_macro` meets the reviewer-approved practical-effect criterion. A threshold of zero tests positive increment; a positive minimum-effect threshold is preferable if justified. The actual threshold remains OPEN and must not be selected after outcomes.

**Inference candidate:** use a source-world cluster bootstrap that reconstructs outer folds and refits the complete learning pipeline in each replicate; preserve all replicates and contexts from each sampled source world. Within each world/policy paired evaluation block, resample common episode indices jointly across policies, or use a validated measurement-error model that propagates the paired evaluation uncertainty. The bootstrap must include the complete model-selection/preprocessing procedure; conditional-on-fitted-fold bootstrap intervals are not the primary uncertainty estimate.

**Multiplicity candidate:** exactly one primary macro estimand and one primary inferential procedure. The 12 cell aggregates and 48 context-cell estimates are secondary. If formal confirmatory claims are made for any secondary contrasts, use one predeclared family of all 60 secondary contrasts with Holm family-wise correction (or a reviewer-approved simultaneous maxT procedure); otherwise label them descriptive and do not use them for confirmatory success claims. No switching between macro and cell-wise success.

**Status:** estimand candidate formalized; practical-effect threshold and inferential details remain OPEN pending review.

## 2. Model, validation, and data architecture

- Analysis row: one search replicate × candidate leaf/context × source world × exploration condition.
- Source-world ID is the only fold/bootstrap cluster identity. Replicate, leaf, policy, and episode are repeated/nested identifiers, not independent clusters.
- Baseline predictors: leaf-specific tree-node count, search wall time, visited-state coverage, subject to exact availability and missingness audit.
- Extended predictors: baseline plus leave-one-run-out peer disagreement on pairwise common-visited support, with a predeclared zero/low-support rule that never selectively drops difficult rows.
- Primary candidate model: OLS with training-fold-only standardization and fixed predictor set; no post-hoc model selection. All learned preprocessing must be inside the estimator pipeline.
- Validation: five-fold grouped-by-source-world outer CV. Any tuning, if permitted, occurs only inside grouped inner folds. The primary fixed OLS candidate should not require tuning.
- Persist episode, run, and prediction layers separately, linked by immutable IDs and hashes. Store fold manifests, predictions, chosen hyperparameters (if any), model hashes, and source row IDs.
- All historical v6.44–v6.49 data remain development-only. A fresh development pilot is not confirmatory. Confirmatory worlds must come from a disjoint seed family and remain locked until G6.

## 3. What v6.57 does and does not decide

| Item | v6.57 disposition |
|---|---|
| RT-03 separate vs pooled | Review candidate proposed; OPEN |
| RT-04 equal-resource operational comparator | Explicitly out of primary predictive claim; operational study comparator OPEN |
| RT-05 precision | Pilot-based fixed-N rule proposed; 5% target provisional; numeric N OPEN |
| RT-06 primary estimand | Formula proposed; benchmark-standardized only; effect threshold and approval OPEN |
| RT-07 full-pipeline uncertainty | Requirements clarified; end-to-end bootstrap integration still outstanding |
| RT-08 causal/operational benefit | Excluded from predictive claim; separate randomized intervention required |

No independent reviewer has yet accepted these recommendations. The authors must not describe them as externally validated.

## 4. Reviewer decision protocol

The independent reviewer must:
1. attest expertise, independence, prior involvement, and conflicts;
2. review the v6.50 design audit, v6.51 red-team findings, v6.52–v6.56 engineering changes, and this v6.57 memo;
3. mark each RT decision ACCEPT / REVISE / REJECT / UNABLE TO ASSESS;
4. supply rationale and required evidence for every blocking item;
5. sign/date the reviewed version and record the exact workspace and memo hashes;
6. have all blocking comments resolved in a versioned amendment before G0 can be considered closed.

A completed response template without a qualified reviewer is not a review. Internal author agreement is not independent review.

## 5. Execution boundary and gate state

No worlds, UCT searches, evaluation episodes, seeds, or confirmatory runs were generated in v6.57. No exploration coefficient was selected or changed. No raw historical outcome was reconstructed. No gate is promoted.

G0 OPEN; G1 NOT PASSED; G2 OPEN/incomplete; G3 OPEN/not demonstrated; G4 OPEN / NOT PASSED; G5 OPEN/incomplete; G6 NOT FROZEN.

**Next dependency:** obtain qualified independent human review and resolve blocking comments. Only then may the team request authorization for a disjoint fresh-development pilot. Confirmatory seed generation remains prohibited until all master-plan gates and G6 freeze requirements are satisfied.
