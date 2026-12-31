# AETHER v7.49–v7.53 Engineering Amendment

**Active branch:** `current/v6.2`  
**Parent:** v7.48  
**Checkpoint:** v7.53  
**Date:** 2026-12-05

## Executive summary

This batch closes the most immediate validation gap in BAMCP by adding an independent exact finite-horizon Bayes-adaptive oracle for tiny Arena states. It adds uncertainty summaries to the existing local timing calibration, introduces a fail-closed development-only matched-comparison contract, prepares a hash-bound packet for a genuinely external comparator review, and publishes a conservative G4 eligibility assessment. No confirmatory experiments or gate promotions were performed.

## v7.49 — Independent exact BAMCP oracle

Added `src/aether_v6/bamcp_exact_reference_v749.py`. The reference enumerates Beta-binomial probe outcomes and Bernoulli harvest outcomes with its own transition/value recursion. It does not call production `arena.transition`, `beta_binomial_probabilities`, `ExactStatefulDP`, or BAMCP internals. A fixed tiny case compares BAMCP's selected root action and sampled return estimate with the exact Bayes-adaptive value. This validates one tiny finite Arena case, not general BAMCP reproduction or asymptotic convergence.

## v7.50 — Calibration uncertainty

Added `diagnostics/LOCAL_NATIVE_WORK_CALIBRATION_v750.json`, a v2 artifact derived from the 11 existing replicate-level timing observations for each fixed microbenchmark. It reports deterministic 20,000-draw percentile-bootstrap intervals for the median, replicate MAD, and relative MAD. The loader accepts legacy v1 artifacts and validates v2 interval coverage, interval ordering, point-estimator consistency, replicate count, confidence level and manifest digest.

The converter still uses the point median. Interval propagation into budget uncertainty is not implemented. With only 11 replicates, intervals are descriptive and do not support broad inferential claims. Hardware/workload restrictions remain unchanged.

## v7.51 — Matched comparison contract

Added `MatchedComparisonContract` and `compare_matched_contracts`. It composes objective equality, budget equality, workload fingerprint equality and run-protocol digest equality. It is deliberately restricted to `development_only`; attempting to use it for a confirmatory stage fails closed. This is contract validation, not evidence that a real benchmark has achieved parity.

## v7.52 — External review packet

Added a source-hash-bound reviewer packet and review instructions. The packet lists the exact files, review questions, and required reviewer identity/independence declaration. Its status is `NOT_REVIEWED`; no external reviewer has been obtained. Packet preparation is not review completion.

## v7.53 — G4 eligibility and development protocol

Added a development-only comparator protocol and a conservative G4 eligibility assessment. All five comparator families remain development-only and ineligible for confirmatory comparator claims. Canonical published case reproduction, independent external review, and empirical matched-budget parity remain outstanding. The protocol is specified but was not executed as a benchmark.

## Validation

- New focused tests: see `diagnostics/TEST_VALIDATION_v7_53.md`.
- The independent BAMCP exact-oracle tests passed.
- Calibration v2 digest and uncertainty validation tests passed.
- Matched comparison contract mismatch and development-only guard tests passed.
- Full-suite status is reported separately; no broad suite pass is claimed unless all partitions are completed.

## Scientific status and preservation

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN. Track B v4, Track A negative findings, and P0–P11 historical evidence remain frozen. No confirmatory seeds, confirmatory runs, tuning campaigns, gate promotions, or paper drafting were performed.
