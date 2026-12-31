> **Historical snapshot:** This P0–P3 audit predates the official P4/P5 integration. For current phase mapping and status, use `docs/PHASE0-5_SYNC_AUDIT.md` and `docs/PROJECT_STATUS_AS_OF_2026-11-28.md`.

# AETHER Phase 0–3 synchronization audit

**Audit date:** 27 November 2026  
**Scope:** cross-phase contracts, benchmark identity, mathematical targets, reproducibility and package integrity.

## Verdict

The phases are **compatible as a staged research pipeline, but not identical benchmarks and not 100% empirically calibrated**. The one-step interfaces that should coincide were checked directly and match. The different multi-step objectives are explicitly documented and must not be compared as if they were the same target.

## Cross-phase contract checks

| Contract | Result | Evidence |
|---|---|---|
| P1 environment ↔ P2 posterior parameters | PASS | Both use the same nine contextual response counts; only the selected action-context row is incremented. |
| P1 posterior predictive ↔ shared estimator posterior helper | PASS | Added automated check comparing all three predictive rows for nonzero contextual counts. |
| P1 DP ↔ P2 posterior-mean action value at horizon 1 | PASS | Exact equality of optimal value and root action for symmetric and asymmetric priors. |
| P2 conditional Q ↔ P3 exact fixed-policy Q at horizon 1 | PASS | Exact equality for the same theta, payoff and root action. |
| P2 ↔ P3 Monte Carlo estimators at horizons >1 | NOT SAME TARGET | P2 terminates after one action; P3 continues with posterior-predictive greedy policy. |
| P1 DP ↔ P3 at horizons >1 | NOT SAME POLICY | P1 uses Bayes-optimal contingent actions; P3 uses a fixed greedy continuation after the forced root action. |
| P0 historical record ↔ P1+ implementation | TRACEABLE WITH VERSIONED CHANGE | P0 records the original research audit and says P1 had not started at that historical point. P1 subsequently records owner approval of the T1 simplification. Original P0 material is preserved rather than rewritten. |

## Defect found and corrected

`estimate_evpi()` accepted odd posterior sample counts. Its two-half diagnostic took an unweighted average of the two half-sample means. With odd sample counts, the halves have different sizes, so that average did not equal the pooled nested-Monte-Carlo estimate, contrary to the documented identity.

Correction: weight each half estimate by its actual sample count. Added a regression test with five posterior samples. The two-half field now equals the pooled estimate for both even and odd sample sizes, as the documentation states.

## Benchmark configuration differences (intentional, must remain explicit)

- P1 reference configuration: symmetric Dirichlet(1,1,1), horizons 4 and 6 (8 extension).
- P2 EVPI demonstration: symmetric prior; P2 nonzero computational-regret grid: Dirichlet(1.1,1,1), because the symmetric cyclic game has a three-way root tie.
- P3 multi-step estimator grid: Dirichlet(1.2,1.0,0.9), horizons 2 and 3, to avoid the same root tie.
- P2 is one-step with termination after the current action.
- P3 is multi-step under posterior-predictive-greedy continuation.
- P1 is the exact Bayes-optimal adaptive finite-horizon oracle.

These differences are valid for the stated diagnostic purposes, but results across these settings are not directly comparable without rerunning them under a common prior, payoff, state and continuation policy.

## What “calibrated” does not mean here

The current phases establish software-contract consistency and selected estimator correctness checks. They do **not** establish statistical calibration of opponent probabilities or uncertainty intervals. There is no complete held-out calibration study (e.g. log loss, Brier score, reliability diagrams, interval coverage) across opponent regimes. P2 EVPI still uses a 200,000-draw numerical reference, not an analytic posterior integral. P3 posterior integration is finite Monte Carlo.

## Reproducibility

- Cross-phase integration tests added.
- Odd-sample EVPI split diagnostic corrected and regression-tested.
- Full suite: 83 tests passed after correction.
- The earlier Phase 0–3 report remains historical; this file is the synchronization audit addendum.
