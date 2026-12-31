# AETHER v6.13 — test-runtime audit and validation status

Date: 2026-12-01

## Scope

v6.13 addresses two test-harness bottlenecks exposed during the v6.12 full-suite rerun. No research algorithm, benchmark result, seed, or gate decision was changed.

## Changes

1. `tests/test_ids_optimizer_v67.py`: retained the independent 2,001-point dense pairwise grid but vectorized evaluation over the grid. This removes Python-level loops over every grid point without changing the tested candidates or acceptance criterion. The optimizer test file now completes in 0.06 seconds (13 tests).
2. `tests/test_voc.py`: reduced the paired VOC pilot smoke test from two seeds × four computation steps × 300 outer samples to two seeds × one step × 32 outer samples. The test still checks all four methods on paired latent worlds, nonnegative simple regret, and shared latent-world identity. It is a wiring/smoke test, not an estimator-accuracy experiment. The separate Dynamic VOC reproducibility and multi-root tests retain their own checks. The VOC test file completes in 0.35 seconds (6 tests).

## Verification

- IDS optimizer tests: **13 passed**.
- VOC tests: **6 passed**.
- A full package run was attempted repeatedly and still exceeded the 300-second execution limit in the aggregate run, despite the identified test reductions. Verbose output showed the run reaching the VOC section, but the aggregate suite is **NOT VERIFIED** for v6.13. Do not infer a full-suite pass from the individually passing files.
- `python -m compileall -q src tests`: **passed**.
- No benchmark experiments or confirmatory runs were executed.

## Scientific interpretation

This increment improves test efficiency and smoke-test scope only. It does not improve IDS/V-IDS endpoint integration, establish canonical baseline fidelity, or promote any research gate.

## Gate status

G0 awaiting independent human review; G1 not passed; G2, G3, G4, G5 open/incomplete; G6 not frozen. No confirmatory seed manifest exists.

## Resume

Read this file, then `current/v6.2/STATE.md`, `governance/GATE_LEDGER.md`, and `governance/NEXT_V6_EXECUTION_LOG.md`. Continue the v6 active branch at `current/v6.2/`; do not modify historical archives.


## v6.14 — KG horizon applicability audit

- Clarified that `kg_values` is exact one-step KG for independent Beta-Bernoulli arms, not a finite-horizon multi-step optimal planner.
- Added independent exact two-step DP counterexample: for alpha=[1,1,2], beta=[2,3,3], one-step KG selects arm 0 while exact two-step DP selects arm 1. This is expected myopic-policy behavior, not a defect in canonical KG.
- Added validation for empty, malformed, non-finite, zero and negative posterior parameters.
- Targeted KG tests: 11 passed; compileall passed.
- G4 remains OPEN; no confirmatory seeds or experiments generated.
