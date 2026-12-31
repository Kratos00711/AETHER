# AETHER v6.53 — Internal Adversarial Protocol Audit and Resolution

**Date:** 3 December 2026  
**Base workspace:** Complete v6.52 integrated workspace  
**Classification:** Internal red-team audit and software hardening; not external review, preregistration, or confirmatory evidence.

## Executive decision

v6.53 re-opened the exact v6.51 red-team findings and v6.52 implementation. It identified and repaired three implementation defects/weaknesses in the reusable statistical primitives:

1. NumPy object-array sampling could mis-handle tuple-valued world/episode identifiers because an array of tuples can become multidimensional. Sampling now selects integer positions into the Python identifier list.
2. Paired episode bootstrap validated reward finiteness only after sampling. A non-finite outcome could escape detection if its episode was not selected in a particular replicate. The full policy × episode outcome table is now validated before resampling.
3. Compute-cost validation accepted fractional memory-byte values and did not enforce consistency between elapsed wall time, deadline, and the deadline-missed flag. It now requires an integer byte count and consistent deadline status.

The grouped-fold label validation was also reduced from repeated full scans to a single pass, avoiding avoidable quadratic work in the number of source-world rows/clusters.

These are software-level fixes. They do not constitute validation of a complete analysis pipeline, establish statistical validity of the proposed estimand, or close any research gate.

## 1. Exact source findings

### RT-01 — Bootstrap copies split across folds (Critical)

**v6.52 status:** grouped fold assignment and cluster bootstrap primitives exist; they are not integrated into the full confirmatory pipeline.

**v6.53 audit:** source-world identity remains the grouping key; repeated rows with the same source-world ID receive one fold. Cluster bootstrap draws are selected by integer positions to support tuple-valued IDs safely.

**Disposition:** PARTIALLY MITIGATED at primitive level. Still OPEN for end-to-end pipeline integration, provenance checks, and nested-CV tests on a realistic synthetic fixture. A bootstrap draw ID must remain distinct from the source-world ID in downstream records.

### RT-02 — Missing paired episode-level evaluation outcomes (Critical)

**v6.52 status:** helper exists, but v6.49 did not preserve episode-level raw rewards; it cannot be retrospectively applied to v6.49.

**v6.53 audit:** discovered that finite-value validation occurred only on sampled episodes. Fixed to validate every persisted reward before any draw. Tuple-valued episode IDs are now supported without NumPy shape coercion.

**Disposition:** SOFTWARE DEFECT FIXED; DATA GAP OPEN. Future experiment logging must persist policy × context × condition × source-world × episode identifiers, reward values, random-stream/pairing provenance, and evaluation configuration. Historical v6.49 episode outcomes must not be fabricated.

### RT-03 — Separate versus pooled context models (High)

**v6.52 status:** separate context × condition models are only a candidate proposal; reviewer decision pending.

**v6.53 audit:** no empirical or theoretical basis in the supplied records justifies choosing pooled or separate models now. Pooling changes the estimand and can impose cross-context parameter sharing.

**Disposition:** OPEN. Require a prespecified comparison rationale, context-specific sample-size feasibility, and a single primary model choice before registration. Do not select based on confirmatory outcomes.

### RT-04 — No concrete equal-resource comparator (High)

**v6.52 status:** cost-record schema exists; comparator and objective are undefined.

**v6.53 audit:** schema now rejects fractional memory bytes and inconsistent deadline flags. This only validates record shape/consistency; it does not establish comparable resources.

**Disposition:** PARTIALLY MITIGATED at schema level; scientifically OPEN. Before any comparison, define the operational objective and resource envelope, concurrency/scheduling policy, hardware/software environment, warm-up policy, repetitions, failure/deadline treatment, and comparator acquisition policy. Report aggregate CPU, elapsed latency, coordination, peak memory, and deadline misses separately; do not collapse them into an arbitrary scalar without a declared utility function.

### RT-05 — Run-level MC precision cannot transfer to leaf-level estimands (High)

**v6.52 status:** fixed conservative episode budget by stratum proposed; independent fresh-development pilot required.

**v6.53 audit:** no source data in the workspace supports transferring the v6.49 run-level precision ratio to leaf-level outcomes.

**Disposition:** OPEN. Design a disjoint development pilot with leaf/context/condition-level paired outcomes and a prespecified precision target. Freeze episode counts by stratum before held-out evaluation. Pilot data must not enter confirmatory inference.

### RT-06 — Primary macro estimand and 48 secondary estimates hierarchy (High)

**v6.52 status:** one primary test and multiplicity family proposed but not finalized.

**v6.53 audit:** no defensible weighting rule or practical-effect threshold is established by the supplied evidence. Equal context weighting is a design choice, not a neutral default.

**Disposition:** OPEN. Specify target population, context weights, direction of effect, scale, aggregation, missing-stratum policy, practical-effect threshold, primary null/alternative, and a secondary family with its multiplicity method. Freeze these before any confirmatory data access.

### RT-07 — Fold refitting, duplicate clusters, selection, determinism (High)

**v6.52 status:** deterministic grouped fold and row-label primitives exist; full nested model-selection pipeline is absent.

**v6.53 audit:** tuple-ID handling was hardened in bootstrap sampling; group-label validation is now linear-time. The current API still does not implement nested CV, preprocessing fit isolation, missing-data rules, solver determinism, model selection, or full fold-refit orchestration.

**Disposition:** PARTIALLY MITIGATED at primitive level; OPEN for pipeline. Need a tested outer grouped evaluation loop with inner grouped selection, fit-only-on-training preprocessing, source-world provenance assertions, fixed seeds/solver tolerances, and reproducible fold manifests.

### RT-08 — Predictive association is not intervention benefit (Critical)

**v6.52 status:** claim boundary retained; no randomized intervention design exists.

**v6.53 audit:** unchanged. Predictive lift does not show that acting on disagreement improves decisions. A causal/operational claim requires a randomized matched-budget intervention comparing a policy that uses the diagnostic against a control policy, with prespecified outcomes and resource accounting.

**Disposition:** OPEN for causal/operational claim. Current manuscript claims must remain predictive/diagnostic only.

## 2. Additional implementation defects fixed

- **ID coercion defect:** tuple identifiers are sampled through integer indices rather than NumPy object-array conversion.
- **Incomplete finite-value validation:** every stored episode reward is validated before resampling.
- **Cost schema type/consistency:** memory is an integer byte count; deadline-missed must match elapsed wall time exceeding the declared deadline.
- **Fold-label validation complexity:** source-world fold consistency is checked in one pass.

## 3. Tests

New regression tests cover:
- tuple-valued source-world IDs in cluster bootstrap;
- tuple-valued episode IDs in paired bootstrap;
- rejection of non-finite rewards even when the bad episode is not drawn;
- rejection of fractional memory-byte values;
- rejection of inconsistent deadline flags.

The combined targeted regression suite executed in this audit: **28 passed** across the v6.52 protocol primitives and the v6.46–v6.49 relevant regression tests. Python compilation is separately recorded. The full integrated test suite was not run; no full-suite pass is claimed.

## 4. Eight-finding disposition summary

| Finding | Severity | v6.53 disposition | Gate implication |
|---|---|---|---|
| RT-01 | Critical | Partially mitigated; pipeline open | No G0/G6 promotion |
| RT-02 | Critical | Helper defect fixed; historical raw data gap open | No retrospective paired inference |
| RT-03 | High | Open | Model choice not frozen |
| RT-04 | High | Schema hardened; comparator open | No equal-cost claim |
| RT-05 | High | Open | No sample-size freeze |
| RT-06 | High | Open | No primary estimand freeze |
| RT-07 | High | Partially mitigated; nested pipeline open | No CV validity claim |
| RT-08 | Critical | Open for intervention claim | No causal/operational claim |

## 5. Gate and experiment restrictions

No research gate is promoted:
- G0 OPEN — no qualified independent human review has occurred.
- G1 NOT PASSED.
- G2 OPEN / incomplete.
- G3 OPEN / not demonstrated.
- G4 OPEN / NOT PASSED.
- G5 OPEN / incomplete.
- G6 NOT FROZEN.

No new worlds, UCT searches, evaluation episodes, confirmatory seeds, or confirmatory runs were generated. No exploration coefficient was selected or changed. v6.44–v6.49 numerical evidence and all historical P0–P11 / Track A / Track B evidence remain unchanged.

## 6. Next required work

1. Integrate grouped folds and source-world bootstrap provenance into an end-to-end nested grouped-CV pipeline.
2. Define and test fit-isolation, missing-data, model-selection, and deterministic-solver rules.
3. Finalize the primary estimand and context weighting without looking at held-out outcomes.
4. Define an actual equal-resource comparator and operational objective.
5. Build a disjoint development pilot protocol for leaf-level evaluation precision.
6. Specify future raw paired episode logging.
7. Keep causal/intervention claims out of the current predictive study.
8. Continue internal adversarial review; do not label it external human review.

**Conclusion:** v6.53 improves the reliability of several protocol primitives and exposes unresolved design choices. It does not make AETHER confirmatory-ready.
