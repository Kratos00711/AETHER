# AETHER v7.54–v7.58 — Canonical Reference-Case Expansion

**Active branch:** `current/v6.2`  
**Parent checkpoint:** v7.53  
**Checkpoint:** v7.58  
**Date:** 2026-12-05  
**Classification:** development-only engineering validation; no confirmatory work

## Executive summary

This batch adds source-anchored reference cases for the comparator families and makes an explicit distinction between reproducing a published mathematical model, validating a restricted implementation against an independent oracle, and reproducing a paper's empirical benchmark. These are different evidence classes and are not interchangeable.

## v7.54 — Canonical source and scope registry

Added `src/aether_v6/canonical_reference_registry_v754.py`. The registry records a primary source, a narrowly stated reference case, its evidence classification, and a blocked overclaim for each comparator family.

The registry intentionally does **not** state that all five canonical paper implementations have been reproduced:

- BMPS has an exact small-instance reference for the paper's Bernoulli metalevel probability model.
- IDS has an analytic two-arm Beta(1,1) reference for regret, optimal-arm probabilities, mutual information and variance information.
- KG has an exact one-step Beta-Bernoulli reference. A separate independent-normal KG closed-form reference checks the classical Gaussian equation; it is not the same model as the production Beta-Bernoulli comparator.
- Dynamic VOC remains a restricted AETHER Gaussian-tree numerical reference. No one-to-one canonical published algorithm matching this implementation was identified; no canonical Dynamic VOC reproduction is claimed.
- BAMCP has multi-case tiny Arena comparisons against an independent exact Bayes-adaptive oracle. This is not a reproduction of the paper's Double-loop, Grid5, Grid10 or Dearden's Maze benchmarks.

## v7.55 — BMPS published model reference

Added `src/aether_v6/bmps_paper_reference_v755.py`, an independent Bellman recursion for Callaway et al. (UAI 2018), Section 4.2. It encodes independent Beta-Bernoulli beliefs, computation-specific Bernoulli observations, posterior count updates, per-computation cost, terminal best posterior mean and a mandatory final STOP action.

The reference is compared against the existing exact metalevel DP on several small cases and one two-arm, 24-computation case (25 total metalevel actions). This validates the mathematical model and recurrence in the stated restricted setting. It does not reproduce BMPS policy training, Bayesian optimization hyperparameters, or the paper's aggregate performance result.

## v7.56 — IDS and KG analytic cases

Added tests for the two-arm independent Beta(1,1) IDS case:

- optimal-arm probabilities: (1/2, 1/2)
- expected regret gaps: (1/6, 1/6)
- variance-information values: (1/36, 1/36)
- mutual information per arm: `(2/3) log(4/3) + (1/3) log(2/3)`

Added `src/aether_v6/gaussian_kg_reference_v756.py`, a separate implementation of the classical independent-normal KG closed form. It is checked against direct one-dimensional normal integration. The production AETHER KG comparator remains independent Beta-Bernoulli one-step KG; the Gaussian formula is a companion source-equation check, not evidence that production code implements correlated-normal KG.

## v7.57 — BAMCP multi-case oracle and Dynamic VOC boundary

Expanded BAMCP validation to three deterministic tiny Arena cases, with different priors, observed counts, investment masks and reward/cost settings. Each search run uses 8,000 simulations and compares the selected root action's estimated return against the exact Bayes-adaptive root Q-value. Tied optimal actions are accepted by Q-value rather than requiring a particular tie-break.

Dynamic VOC receives a repeatable static/dynamic quadrature case under the declared independent-Gaussian-leaf and fixed-root-partition assumptions. The test and registry explicitly classify this as model-specific numerical validation, not reproduction of a general published Dynamic VOC algorithm.

## v7.58 — External review handoff, test collection repair and G4 reassessment

Added a source-hash-bound external review handoff with primary references, implementation files, tests, scope boundaries and reviewer questions. The handoff status remains `PENDING_NOT_OBTAINED`; no external person has reviewed or signed it. No message was sent and no review is represented as completed.

The same version also repairs `pytest.ini` (`pythonpath = . src tools`) after collection exposed two existing experiment-import failures. G4 remains OPEN / NOT PASSED. All comparator families remain development-only. Canonical mathematical reference cases are not empirical matched-budget parity, independent implementation review, or cross-domain generalization.

## Validation

The new canonical-reference test module passes 14 tests. Additional directly relevant test modules pass in isolated runs, for 57 focused tests total. Test collection reaches 790 tests with zero collection errors after adding the workspace root to `pytest.ini` so existing `experiments/` imports resolve. A single uninterrupted repository-wide pass is not claimed; see `diagnostics/TEST_VALIDATION_v7_58.md`.

## Scientific safeguards

- No confirmatory seeds or confirmatory experiments were created or run.
- No tuning campaign or benchmark ranking was run.
- No G0–G6 gate was promoted.
- Track B v4 remains frozen.
- Track A negative findings and P0–P11 historical evidence remain unchanged.
- Paper drafting remains deferred.

## Primary references

1. Callaway, F., Gul, S., Krueger, P. M., Griffiths, T. L., & Lieder, F. (2018). *Learning to select computations*. UAI. https://www.auai.org/uai2018/proceedings/papers/269.pdf
2. Russo, D. & Van Roy, B. (2018). *Learning to Optimize via Information-Directed Sampling*. Operations Research, 66(1), 230–252. https://doi.org/10.1287/opre.2017.1663
3. Frazier, P. I., Powell, W. B., & Dayanik, S. (2008). *A Knowledge-Gradient Policy for Sequential Information Collection*. SIAM Journal on Control and Optimization, 47(5), 2410–2439. https://doi.org/10.1137/070693424
4. Guez, A., Silver, D., & Dayan, P. (2012). *Efficient Bayes-Adaptive Reinforcement Learning using Sample-Based Search*. NeurIPS. https://arxiv.org/abs/1205.3109
5. Guez, A., Silver, D., & Dayan, P. (2013). *Bayes-Adaptive Monte-Carlo Planning*. JAIR, 48, 841–883. https://www.gatsby.ucl.ac.uk/~dayan/papers/guez_jair2013.pdf

