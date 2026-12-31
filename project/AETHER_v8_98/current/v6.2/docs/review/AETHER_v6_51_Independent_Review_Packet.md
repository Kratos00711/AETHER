# AETHER v6.51 — Independent Statistical/Methodological Review Packet

**Review target:** v6.50 independent predictive-value study design, amended by the v6.51 internal red-team audit.  
**Review purpose:** determine whether the proposed fresh-world predictive-value study is scientifically coherent, statistically defensible, reproducible, and appropriately limited in its claims.

## A. Reviewer independence and expertise

Please provide:

- Reviewer name and institutional/professional affiliation:
- Relevant expertise (experimental design, hierarchical data, predictive validation, simulation studies, Bayesian decision theory, computational cost measurement, etc.):
- Prior involvement with AETHER or its authors:
- Conflicts of interest:
- Date and version/hash reviewed:

A reviewer who materially authored the audited design should not be described as independent.

## B. Research question

Does leaf-specific peer policy disagreement add out-of-world predictive information about independently evaluated terminal reward beyond predeclared search diagnostics, under a fixed benchmark context distribution and a clearly stated information/compute regime?

This is a predictive question. It is not a causal question and does not claim that reducing disagreement improves decisions.

## C. Evidence available for review

- v6.44: fresh-world UCT development replication and policy/checkpoint evidence.
- v6.46–v6.48: secondary metric, oracle-action, and held-out predictive audits on v6.44 data.
- v6.49: non-oracle realized-return diagnostic on the same v6.44 worlds and frozen policies, with fresh evaluation RNG.
- v6.50: proposed outcome/estimand, cost, precision, validation, power and multiplicity architecture.
- v6.51: source-level red-team findings, including bootstrap duplicate-world leakage prevention and paired episode-level uncertainty requirements.

All v6.46–v6.49 results remain development/hypothesis-generating evidence. None is independent confirmatory evidence.

## D. Candidate primary design for review

1. Analysis unit: UCT replicate × candidate leaf/context × world × exploration coefficient.
2. Outcome: mean terminal reward from fixed-policy evaluation, retaining episode-level rewards and common-random-number pairing.
3. Baseline: leaf-specific tree-node count, search wall time, visited-state coverage.
4. Extended: baseline plus leave-one-run-out peer disagreement against seven peers on common-visited support.
5. Model: fixed OLS with training-fold-only standardization; no post-hoc feature/model selection.
6. Validation: five-fold grouped-by-source-world CV; all replicates and contexts from a world remain in one fold.
7. Context handling: separate model comparisons for four contexts within each of 12 condition cells; equal context weights within cell and equal cell weights for the macro benchmark estimand.
8. Primary statistic: macro-average relative held-out RMSE reduction.
9. Uncertainty: source-world cluster bootstrap with fold reconstruction and full refitting; all bootstrap copies of a source world stay in one fold; paired episode resampling preserves common-random-number indices.
10. Operational value: separate analysis requiring a predeclared equal-resource comparator, full eight-search cost accounting, and a cost-sensitive objective.

This is a review candidate, not a frozen or preregistered protocol. The reviewer is invited to reject or amend it.

## E. Required decisions

For each item, choose **Accept**, **Revise**, **Reject**, or **Unable to assess**, and explain:

1. Candidate-leaf analysis unit and context weighting.
2. Separate context-specific models versus pooled model with context effects.
3. Definition and support rule for peer disagreement.
4. Baseline predictor fairness and information/compute parity.
5. Fixed model class and preprocessing.
6. Grouped CV and nested world/episode uncertainty procedure.
7. Practical-effect threshold.
8. Evaluation Monte Carlo precision target and fixed episode budget.
9. Equal-resource comparator and operational-cost estimand.
10. Primary/secondary hypothesis hierarchy and multiplicity.
11. Fresh-development sample size and power/coverage simulation.
12. Criteria for G0 closure and later G6 freeze.

## F. Claim boundaries

Please explicitly state whether the proposed design supports:

- [ ] Only conditional predictive increment in this synthetic benchmark.
- [ ] Predictive increment under a defined compute budget.
- [ ] Operational value under a matched-resource comparator.
- [ ] Causal benefit from a disagreement-guided intervention (requires a separate randomized study).

Do not endorse deployment or causal language based only on predictive regression.

## G. Overall recommendation

- [ ] Accept design as written, subject to non-blocking clarifications.
- [ ] Accept after specified revisions.
- [ ] Reject; redesign required.
- [ ] Unable to assess.

**Blocking comments:**

| ID | Issue | Required revision/evidence | Blocking? | Resolution evidence required |
|---|---|---|---|---|
| | | | | |

**Non-blocking comments:**

| ID | Issue | Recommendation |
|---|---|---|
| | | |

**Reviewer rationale:**

[Reviewer to complete]

**Signature/attestation and date:**

[Reviewer to complete]
