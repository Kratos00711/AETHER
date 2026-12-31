# AETHER v8.90 — BBRL FDM prior and sampler invariant audit

**Active branch:** `current/v6.2`  
**Parent checkpoint:** v8.89  
**Date:** 5 December 2026  
**Scope:** implementation-level audit of accurate/inaccurate FDM priors and transition-model sampling for GC, GDL and Grid.

## 1. Why this batch

The v8.89 continuation plan called for auditing prior BBRL reconstructions for assumptions not directly supported by Appendix B. The benchmark implementation distinguishes (a) the structured task/test-MDP distribution and (b) the prior supplied to an agent. This batch tests those two objects separately and checks the local Dirichlet sampler's support and normalization invariants.

## 2. Checks and results

| Benchmark | States | Actions | Sampled transition rows | Max row-sum error | Zero-support violations |
|---|---:|---:|---:|---:|---:|
| GC | 5 | 3 | 15 | 1.11e-16 | 0 |
| GDL | 9 | 2 | 18 | 1.11e-16 | 0 |
| Grid | 25 | 4 | 100 | 2.22e-16 | 0 |

All checks passed for the fixed development seed `20261205`:

- Accurate prior returns the same structured FDM distribution as the test distribution.
- Inaccurate prior is uniform over all successor states (unit concentration at every cell).
- Inaccurate-prior mode preserves the structured benchmark as the test-MDP distribution and preserves its reward tensor.
- Every sampled transition row sums to one within floating-point tolerance.
- Outcomes with zero concentration remain exactly zero in sampled transition rows.

## 3. Interpretation boundary

This is a local implementation invariant audit, not an empirical BBRL experiment and not a reproduction of the authors' C++ implementation. It validates the AETHER sampler against the local Appendix B transcription and Dirichlet support semantics. It does not establish parser defaults, RNG parity, serialization parity, build parity, algorithm parity, or performance parity with upstream BBRL.

Native BBRL source admission remains **BLOCKED** pending immutable source archive/tag metadata and license evidence. Official publisher S1/S2/S3 PDF bytes remain unretrieved. No confirmatory experiment, tuning campaign, paper result, or research-gate promotion is made.

## 4. Validation

- New v8.90 tests: **3 passed**.
- Complete BBRL/FDM-focused regression selection, including the v8.90 tests: **334 passed in 8.97 seconds**.
- No full-repository-suite pass is claimed; the previous v8.89 full-suite attempt timed out at the execution cap.

## 5. Artifacts

- `current/v6.2/src/aether_v6/bayes_rl_bbrl_fdm_sampling_audit_v890.py`
- `current/v6.2/tests/test_bayes_rl_bbrl_fdm_sampling_audit_v890.py`
- `current/v6.2/diagnostics/BBRL_FDM_SAMPLING_AUDIT_v890.json`
- `CURRENT_STATUS_v8_90.md`
- `STATE_v8_90_CONTINUATION.md`

## 6. Next batch

1. Continue source archive and Git tag-object acquisition; do not run native parser/build claims before immutable bytes and license are verified.
2. Continue official publisher S1/S2/S3 retrieval while retaining the ORBI author-manuscript evidence as a separate source class.
3. Extend the source-to-fixture/result traceability audit across historical BBRL diagnostics, keeping synthetic/local checks separate from published empirical outcomes.
4. Preserve the active `current/v6.2` branch and all historical/frozen evidence.
