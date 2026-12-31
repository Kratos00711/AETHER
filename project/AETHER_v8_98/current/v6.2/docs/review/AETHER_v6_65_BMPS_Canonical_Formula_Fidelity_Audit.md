# AETHER v6.65 — BMPS canonical formula-fidelity audit

**Classification:** source/code audit plus deterministic-reference unit tests; development only.  
**Base:** complete v6.64 integrated workspace.  
**Benchmark scope:** Callaway et al. (2018), *Learning to Select Computations*, UAI, Section 3 and Section 4.2 (Bernoulli metalevel probability model).

## Executive finding

The active multi-option BMPS implementation is structurally aligned with the paper's three feature definitions, one-hot computation-to-parameter relevance mapping, constrained linear VOC policy, and positive-score/STOP decision rule. The implementation is not an exact author-code reproduction: the paper's inspected main text does not specify the GP kernel, acquisition settings, initial BO design, or posterior Monte Carlo sample count. These remain explicitly classified as implementation choices.

A new independent quadrature test suite checks two-arm global VPI and computation-specific VPI-sub against posterior Monte Carlo estimates and their reported standard errors. The same suite checks the simplex/cost-weight parameterization at boundary and interior points. This is numerical unit validation, not paper-scale benchmark evidence.

## Source-to-code audit

| Paper requirement | Active implementation | Audit status |
|---|---|---|
| VOI₁ for computation cᵢ | Predictive Bernoulli success/failure update followed by expected best posterior mean | Formula aligned |
| Global VPI | E[maxᵢ θᵢ] − maxᵢ E[θᵢ] | Formula aligned; Monte Carlo estimate |
| VPI-sub | For cᵢ, reveal θᵢ while all other parameters remain at their current beliefs | Formula aligned with one-hot f(cⱼ,i)=1(j=i) |
| Linear estimated VOC | w₁VOI₁ + w₂VPI + w₃VPI-sub − w₄cost | Formula aligned |
| Weight constraints | First three weights on unit simplex; w₄∈[1,h] | Validation and protocol parameterization aligned |
| Action selection | Select highest-scoring computation only if its score is positive; otherwise STOP | Aligned with STOP VOC=0 convention |
| Direct policy search | Maximize expected metalevel return over weights | Objective aligned |

The multi-option episode evaluator returns latent selected-arm mean minus computation costs. This is the paper's posterior-expected terminal reward evaluated under sampled latent worlds; it is a variance-reduced score relative to sampling a final Bernoulli reward. It must not be mislabeled as a sampled terminal Bernoulli outcome.

## Numerical validation

Added `tests/test_bmps_fidelity_v665.py`:

- Independent deterministic quadrature for two-arm global VPI.
- Independent deterministic quadrature for each computation-specific VPI-sub.
- Monte Carlo comparison against quadrature using reported Monte Carlo standard errors.
- Three-arm VPI-sub checks against the one-hot relevance interpretation.
- Simplex and cost-weight mapping checks, including boundaries.
- Fixed-seed reproducibility and nonnegative reported Monte Carlo standard errors.

Focused BMPS regression command covered the new tests and existing BMPS, protocol, VPI, Monte Carlo, DQN, and resource-accounting tests: **40 passed**, one existing scikit-learn Gaussian-process noise-level convergence warning. No full integrated suite was run; full suite remains **NOT VERIFIED**.

## BO and protocol fidelity limits

The source establishes Bayesian optimization over the constrained weights and direct policy search, but the inspected main text does not identify:

- GP covariance/kernel and hyperparameter settings;
- acquisition function and exploration parameter;
- initial design strategy and number of initial random points;
- posterior Monte Carlo sample count or numerical integration settings.

Current GP kernel, expected-improvement acquisition, candidate pool, stick-breaking simplex map, and 3,000 feature draws in the budget-separated runner are therefore implementation choices, not paper-specified author settings.

The paper reports ten BO iterations with 1,000 training episodes each, evaluates five best weight vectors over 5,000 additional episodes, then evaluates the selected policy on 2,000 test episodes per condition. The inspected prose does not unambiguously state whether the 5,000 selection episodes are per candidate or pooled across candidates. The current protocol's per-candidate interpretation remains a declared operational interpretation, not a resolved source fact.

The exact discrete computation-cost vector is still unresolved; only the reported range 10⁻⁴ to 10⁻¹ is source-supported by the inspected text.

## What was not done

- No 10 × 1,000 paper-scale BO grid.
- No five-candidate 5,000-episode shortlist evaluation.
- No 2,000-episode full test grid.
- No 5,000,000-step DQN training.
- No h=25 exact-DP full-grid sweep.
- No matched-resource baseline comparison.
- No confirmatory seed generation or confirmatory experiment.
- No gate promotion.

## Gate state

Unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

## Primary source

Callaway, F., Gul, S., Krueger, P., Griffiths, T. L., & Lieder, F. (2018). *Learning to Select Computations*. UAI 2018. https://www.auai.org/uai2018/proceedings/papers/269.pdf

Relevant source text: Sections 3 and 4.2, especially the feature definitions and policy constraints, and the Bernoulli metalevel probability benchmark description and evaluation procedure.
