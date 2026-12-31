# AETHER v7.27 — Repeatability and Comparator Roster Checkpoint

**Date:** 4 December 2026  
**Active branch:** `current/v6.2`

## Completed
- v7.26 deterministic artifact signature and two-run comparison utility.
- Explicit exclusion of volatile timing/resource telemetry from deterministic signatures.
- Optional direct-adapter execution-context identity binding.
- Process-level lifecycle failure and timeout regression coverage.
- v7.27 exact expected-method roster support in matched-comparison audits.
- Fail-closed validation for invalid `minimum_methods`.

## Validation
- 49 tests passed across repeatability, direct-adapter context, and comparator/resource-accounting modules.
- 5 isolated lifecycle tests passed, including process failure and timeout paths.
- 36 pipeline, evaluation contract, preflight, and launcher-preflight tests passed.
- 12 resource-sampling and workload instrumentation tests passed.
- 5 contract-bound comparator panel audit tests passed.
- Total across these separately executed groups: **107 passed**.
- `compileall` passed.
- AST parsed 212 Python files with zero errors.
- JSON parsed 1,275 files with zero errors.

## Limitations
- The full integrated suite was not run in one invocation and remains unverified.
- Artifact-signature agreement is not independent replication or cross-platform determinism.
- Direct-adapter context enforcement remains opt-in.
- Exact comparator roster validation only applies when callers provide `expected_method_ids`.
- No new canonical comparator implementations or scientific budget-equivalence claims are established.

## Scientific status
G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

No confirmatory seeds or experiments were run. Track B v4 remains frozen and unchanged. No paper drafting.
