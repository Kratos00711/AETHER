> **Historical snapshot:** This P0–P4 audit predates the P5 integration. For current phase mapping and status, use `docs/PHASE0-5_SYNC_AUDIT.md` and `docs/PROJECT_STATUS_AS_OF_2026-11-28.md`.

> **Authoritative phase-map correction (28 Nov 2026):** The uploaded archive's local P3/P4 labels were not the master-plan P3/P4. The earlier T1 multi-step estimator and statistical-calibration work is preserved as supporting validation. Official P3 is now Arena-N and B0–B7; official P4 is the THINK router. See `PHASE3_4_CORRECTION_AUDIT.md`.

# AETHER Phase 0–4 synchronization audit

**Audit date:** 28 November 2026  
**Audited artifact:** Phase 0–4 statistical-calibration archive supplied in this conversation  
**Verdict:** Cross-phase software and benchmark synchronization checks PASS after the corrections recorded below. Statistical calibration is supported only for the tested stationary, correctly specified T1 model and the specified P2/P3 estimator targets; it is not universal calibration.

## 1. Historical and phase-contract consistency

| Boundary | Check | Result | Interpretation |
|---|---|---|---|
| P0 → P1 | Historical report vs later implementation | PASS | P0 remains an immutable historical audit. P1's later owner-approved T1 simplification is a versioned continuation, not a rewrite of P0. |
| P1 → P2 | Contextual count-state and posterior parameters | PASS | Both use the same nine counts and increment only the selected action-context row. |
| P1 → P2 | Posterior predictive vs shared posterior helper | PASS | Automated nonzero-count test compares each context's predictive vector. |
| P1 → P2 | Exact DP vs posterior-mean one-step action values | PASS | Value and lowest-index maximizing action agree for symmetric and asymmetric priors. |
| P2 → P3 | One-step conditional Q vs P3 exact fixed-policy Q at horizon 1 | PASS | Same theta, payoff, counts and forced root action yield equal action values. |
| P2 ↔ P3 | Multi-step estimator targets | INTENTIONALLY DIFFERENT | P2 is one-step/terminal; P3 continues with posterior-predictive-greedy policy after the forced root action. |
| P1 ↔ P3 | Multi-step policy targets | INTENTIONALLY DIFFERENT | P1 DP is Bayes-optimal contingent planning; P3 is a fixed continuation-policy estimator benchmark. |
| P1/P2/P3 → P4 | Calibration target linkage | PASS WITH SCOPE LIMIT | P4 exercises the same T1 posterior helper, payoff and estimator APIs, but uses its explicitly configured prior/horizons and distinct calibration targets. |

## 2. Phase 4 experiment/configuration synchronization

The initial Phase 4 package had three documentation/build synchronization defects: the README said statistical calibration was absent, the CI job name still said Phase 0–3, and the Phase 4 YAML file was not read by the experiment script (the script duplicated its values as constants).

Corrections in this audited revision:

- `scripts/run_statistical_calibration.py` now loads `configs/phase4/statistical_calibration.yaml` as its runtime source of truth, including the P3 prior and horizons.
- `tests/test_phase4_sync.py` verifies configuration-to-runtime wiring, result/report agreement, and README/CI references.
- CI job is now named `phase0-through-phase4-tests` and runs the Phase 4 calibration script.
- README now points to this P0–P4 audit and no longer says calibration is absent.
- Phase 4 script console output includes P3 coverage alongside P1 and P2 results.

Re-running the calibration script with the versioned configuration reproduced the recorded point estimates and coverage values for the same seed and environment.

## 3. Phase 4 statistical calibration results

| Target | Estimate | Nominal | Interpretation |
|---|---:|---:|---|
| P1 multiclass Brier score | 0.636722 | — | Proper predictive score; compare only under the same task/distribution. |
| P1 log loss | 1.055955 | — | Proper predictive score; lower is better on a common evaluation set. |
| P1 top-label ECE (10 bins) | 0.005386 | — | Small binned calibration gap; ECE depends on binning. |
| P1 Dirichlet marginal interval coverage | 89.9194% | 90% | Near nominal under the prior-predictive generator. |
| P1 Dirichlet marginal interval coverage | 94.9495% | 95% | Near nominal under the prior-predictive generator. |
| P2 EVPI MC interval coverage | 95.3125% | 95% | Near nominal against a high-draw numerical reference, not analytic truth. |
| P3 fresh-trajectory return interval coverage | 98.2707% | 95% | Conservative in this discrete-return experiment. |
| P3 conditional-mean t-interval coverage | 95.1042% | 95% | Near nominal for the specified fixed continuation policy. |

Full confidence intervals, sample counts and settings are in `docs/phase4/STATISTICAL_CALIBRATION_REPORT.md` and `results/phase4/STATISTICAL_CALIBRATION_RESULTS.json`.

## 4. Remaining intentional differences and scientific limits

- P1 uses the symmetric Dirichlet(1,1,1) reference prior; P2's nonzero computational-regret diagnostic and P3 use asymmetric priors to avoid a three-way symmetric root tie; P4's P1/P2 calibration uses (1,1,1) and its P3 calibration uses (1.2,1.0,0.9). These are declared configurations, not hidden mismatches.
- P2 EVPI coverage is checked against a 120,000-draw numerical reference per posterior state. Reference Monte Carlo error is not included in the nominal interval; this is not an analytic EVPI calibration proof.
- P3 intervals target the fixed posterior-predictive-greedy continuation policy after a forced root action. They do not target P1's Bayes-optimal full-horizon policy.
- P4 is a prior-predictive study with a correctly specified stationary Dirichlet-categorical opponent. It does not establish robustness to prior misspecification, nonstationary/adversarial opponents, or arbitrary adaptive policies.
- No complete THINK/PROBE/ACT controller is validated by these phases. No novelty or performance-superiority claim follows.

## 5. Reproducibility and package checks

The audited revision was checked by running the complete test suite, all phase validation/calibration scripts, Phase 0 integrity checks, runtime-lock checks, both checksum manifests, and a clean extraction of the final ZIP. See `TEST_RESULTS.txt` for the exact recorded outcomes.
