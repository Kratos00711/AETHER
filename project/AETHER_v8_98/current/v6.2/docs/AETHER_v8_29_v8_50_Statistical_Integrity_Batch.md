# AETHER v8.29–v8.50 — Statistical Integrity and Reproduction Guardrails

Date: 2026-12-05  
Active line: `current/v6.2`  
Scope: source-aware statistical safeguards for BBRL-style paired MDP benchmark analysis. This batch does **not** reproduce the original BBRL C++ implementation and does **not** constitute a confirmatory AETHER experiment.

## Why this batch exists

The BBRL paper describes evaluation over sets of MDPs drawn from test distributions and reports performance and computation-time comparisons. Its paper and software are distinct evidence objects: the paper is available and identifies the original C++ library/repository, but the exact native source revision, S2/S3 supplement bytes and native exporter behavior remain unverified in this workspace. The AETHER-side tools below make analysis assumptions explicit and fail closed when the data structure violates the declared independent-unit design.

## Ten substantive workstreams

1. **Inferential-unit hierarchy (v8.29):** MDP is the declared independent unit for the one-score-per-MDP design. Repeated trajectories within one MDP are flagged as pseudoreplication risk under an iid-MDP analysis; duplicate MDP/trajectory keys are rejected.
2. **Paired alignment (v8.30):** method outcomes are joined by exact MDP identity; missing or duplicated keys fail closed. Direction (`A-B` versus `B-A`) is explicit.
3. **Paired bootstrap interval (v8.31):** deterministic percentile bootstrap resamples MDP-level paired differences, with seed and resample count recorded. It is explicitly not asserted to be universally calibrated.
4. **Paired sign-flip inference (v8.32):** exact enumeration for up to 20 pairs; seeded Monte Carlo with plus-one correction above that. The sign-exchangeability assumption is disclosed rather than inferred from pairing alone.
5. **Multiplicity control (v8.33):** Holm step-down adjustment returns adjusted p-values in original comparison order and controls family-wise error under arbitrary dependence.
6. **Effect-size reporting (v8.34):** mean paired difference, paired-difference sample SD and Cohen's `d_z` are reported together; zero-variance cases are handled explicitly.
7. **Missingness and exclusions (v8.35):** missing, null, unexpected and duplicate records are reported. No silent complete-case deletion or imputation is permitted.
8. **Power planning (v8.36):** normal-approximation paired sample-size planning is provided as a planning aid only, with assumptions and limitations recorded. It is not a substitute for a simulation-based design under skew/heavy tails.
9. **Randomness provenance (v8.37):** seed, generator, purpose and a stable provenance digest are recorded; documentation warns that a seed alone does not establish full reproducibility.
10. **Preregistration contract (v8.38):** required estimand, inferential unit, primary comparison/outcome, direction, alpha, multiplicity family, missing-data policy, seed, sample size, exclusions and analysis commit are required before a preregistration manifest can pass.

## Integrated release checkpoints

| Checkpoint | Deliverable |
|---|---|
| v8.29 | Observation hierarchy audit |
| v8.30 | Exact paired-MDP alignment |
| v8.31 | Deterministic paired bootstrap CI |
| v8.32 | Exact/Monte Carlo sign-flip test |
| v8.33 | Holm family-wise error adjustment |
| v8.34 | Paired effect-size report |
| v8.35 | Missingness/exclusion fail-closed audit |
| v8.36 | Paired normal-approximation power planner |
| v8.37 | Seed and RNG provenance record |
| v8.38 | Preregistration admission contract |
| v8.39 | Integrated statistical guardrail report |
| v8.40 | CLI interface and JSON input/output |
| v8.41 | Unit-level tests for the ten workstreams |
| v8.42 | Negative/edge-case tests |
| v8.43 | Methodological documentation |
| v8.44 | Synthetic-only diagnostic fixture and validation record |
| v8.45 | Source/evidence boundary review |
| v8.46 | BBRL paper/repository identity recorded; no source revision inferred |
| v8.47 | Gate non-promotion contract checked |
| v8.48 | Reproduction-readiness limitations enumerated |
| v8.49 | Focused validation and smoke checks |
| v8.50 | Full-workspace archive and continuation checkpoint |

## Statistical contract and limitations

- The unit of pairing is the MDP ID. If the benchmark actually contains repeated trajectories per MDP, those observations are nested and need a cluster-aware or hierarchical analysis; the current iid-MDP utility rejects this structure rather than treating trajectories as independent MDPs.
- The percentile bootstrap and sign-flip procedures are supplementary analysis tools. The former can be poorly calibrated for small samples or strongly skewed distributions; the latter requires sign-exchangeability under the null.
- Holm correction applies to a declared family of tests. The analyst must define that family before inspecting results; the code does not infer it.
- The power planner is a normal approximation for a paired mean difference and depends on an externally justified SD and minimally relevant effect.
- The statistical guardrail report can return `ANALYSIS_READY_NOT_GATE_PASS`; this is deliberately not a research-gate promotion.
- No N=500 benchmark, hyperparameter tuning, confirmatory experiment, native C++ build, native execution, or parity test is performed in this batch.

## Source boundary

The 2016 paper identifies BBRL as a C++ library for discrete state/action spaces and points to `https://github.com/mcastron/BBRL`. The repository landing page is now directly inspectable: it identifies the public `master` branch, 104 commits, 13 releases, a BBRL 2.0 release dated 2016-02-18, and a GPL-2.0 license label. The repository history and data/distributions folder links could not be opened by the retrieval layer, so no immutable commit SHA or source archive hash was established. The paper landing page identifies S2 as “MDP distributions in detail” and S3 as “Paired sampled Z-test”. This batch's Python statistical guardrails are AETHER-authored independent utilities, not code extracted from those supplements or the C++ repository. The exact S2/S3 PDF bytes and immutable upstream commit were not acquired in this batch; therefore the earlier GC FAQ/Appendix B discrepancy and original exporter formula ambiguities remain unresolved.

## Validation

- New focused tests: 17 passed.
- Previous v8.21–v8.23 tests: 8 passed.
- Previous v8.25–v8.27 tests: 4 passed.
- Total focused tests in this validation batch: 29 passed.
- Full repository suite: not run.
- Synthetic CLI smoke test: recorded separately; it is not experimental evidence.

## Gate status (unchanged)

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

## Next critical actions

1. Acquire and hash the exact S2 and S3 supplement files.
2. Resolve the immutable BBRL source commit and obtain the corresponding source archive.
3. Reconcile the GC FAQ/Appendix B row against original distribution fixtures.
4. Compare original exporter confidence-interval and paired-test calculations against the literal paper formulas and conventional alternatives.
5. Only after native-source conformance is established, proceed to a controlled reproduction protocol; do not treat this statistical utility batch as a substitute.

## References

- Castronovo, M., Ernst, D., Couëtoux, A., & Fonteneau, R. (2016). *Benchmarking for Bayesian Reinforcement Learning*. PLOS ONE 11(6): e0157088. https://doi.org/10.1371/journal.pone.0157088
- Author-identified source repository: https://github.com/mcastron/BBRL
- Supporting Information S2: https://doi.org/10.1371/journal.pone.0157088.s002
- Supporting Information S3: https://doi.org/10.1371/journal.pone.0157088.s003
