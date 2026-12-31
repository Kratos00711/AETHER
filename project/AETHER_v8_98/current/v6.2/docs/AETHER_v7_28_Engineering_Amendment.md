# AETHER v7.28 Engineering Amendment — Execution Contracts and Integrated Regression

**Date:** 4 December 2026  
**Active branch:** `current/v6.2/`  
**Scope:** end-to-end contract enforcement, complete execution identity, static launcher/seed inventory, bounded-memory dynamic VOC Monte Carlo, and resumable full-suite validation.

## 1. Contract enforcement reaches completed records

The optional draft evaluation contract is now propagated through the direct family execution paths:
- bandit and VOC callback pipelines;
- BAMCP and finite-horizon UCT search pipelines;
- Exact-DP and DQN pipelines;
- BMPS's custom `PipelineRecorder` lifecycle;
- spawn-isolated family dispatch;
- isolated lifecycle and whole-adapter execution.

A supplied contract is checked before execution through the development-only preflight and checked again against the completed `ResourceRecord`. A contract cannot authorize confirmatory execution. Legacy calls that omit contract arguments remain available for historical and non-contract paths.

## 2. Wall-clock measurement provenance is now explicit

`ExecutionContext` and `ResourceRecord` now carry `wallclock_measurement_method`. It is propagated through direct instrumentation, callback pipelines, isolated phase measurement, and phase aggregation.

For contract-bound `equal_wallclock` records, the actual record must match the declared clock method and hardware fingerprint. Missing or mismatched wall-clock provenance fails closed. The clock method is included in the complete run identity used by repeatability signatures and phase-record aggregation.

This field records the declared measurement method; it does not independently validate clock calibration or benchmark fairness.

## 3. Complete run-identity matching across process boundaries

A shared `validate_record_execution_context` helper is now used by:
- direct adapter validation;
- POSIX fork-isolated whole-adapter execution;
- spawn-isolated family execution.

The comparison includes condition ID, budget mode, test-seed block, test-seed manifest digest, evaluation-world manifest digest, hardware fingerprint, software fingerprint, algorithm seed, and wall-clock measurement method.

This closes the earlier gap where spawn/fork boundaries checked only a subset of run identity. It remains a provenance consistency check, not proof of algorithmic equivalence or deterministic execution.

## 4. Experiment launcher and seed inventory

The v7.28 static AST inventory scanned **108 Python files**, including **33 experiment scripts**:
- 15 experiment scripts contain RNG/resampling calls;
- zero calls to the registered current family pipeline entrypoints were detected in the experiment scripts;
- zero static unguarded family-launch candidates were detected;
- zero Python parse errors.

This is discovery evidence only. It does not prove that all launch paths were found, that every script is offline-only, or that seeds are preregistered. Dynamic imports, shell commands, notebooks, generated code, and external launchers can be missed. The RNG-bearing files remain review targets; their use of randomness is not by itself evidence of confirmatory seed allocation.

## 5. Bounded-memory Dynamic VOC computation

The complete integrated test attempt exposed a memory failure in the existing nested Dynamic VOC Monte Carlo test. The implementation allocated full `(outer_samples, inner_samples, group_size)` arrays; at the default 12,000 × 2,048 × 2 setting, each float64 array is approximately 393 MB before additional temporaries.

The implementation now processes outer samples in batches of 256 while preserving the same seeded generator stream. A dedicated small-sample regression test compares the chunked result to the original single-batch formula to 1e-12 absolute tolerance.

The full reference test now passes without the prior process kill. This is an implementation-memory improvement, not a change to the estimator or scientific result claims.

## 6. Resumable integrated test runner

Added:
- `tools/run_integrated_suite_v728.py`
- `tools/pytest_progress_plugin_v728.py`
- `diagnostics/integrated_suite_v728_progress.jsonl`
- `diagnostics/integrated_suite_v728.log`
- `diagnostics/integrated_suite_v728_final_status.json` (canonical full-run summary; the runner status file separately records the resume confirmation)

The runner journals per-test setup/call/teardown outcomes, writes durable completion status from the pytest plugin, and can resume by deselecting tests already recorded as passed. A smoke test verified that completed tests are skipped on resume. The final full-suite run completed successfully.

## 7. Validation

- Full integrated suite: **672 passed, 0 failed, 0 skipped**, 13 warnings, 123.59 seconds.
- Test files: **105**.
- Warnings: 12 POSIX `fork()` deprecation warnings from the isolated-comparator tests and one existing sklearn Gaussian-process convergence warning.
- Focused engineering suites were also run separately during development.
- `compileall`: passed for `src`, `tests`, and `tools`.
- AST parse: **215 Python files**, zero errors.
- JSON parse: **1,279 JSON files**, zero errors.
- Launcher/seed audit: 108 scanned files, zero parse errors.

## 8. Scientific and historical boundaries

No confirmatory seeds were allocated. No confirmatory experiments, tuning campaign, or new scientific result claims were produced. No gate was promoted.

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

Track B v4 remains frozen and unchanged. Track A negative-results evidence and historical P0–P11 / Track B v1–v3 remain preserved. No paper drafting was performed.
