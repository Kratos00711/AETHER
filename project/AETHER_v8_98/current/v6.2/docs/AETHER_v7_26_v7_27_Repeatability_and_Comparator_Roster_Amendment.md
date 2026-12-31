# AETHER v7.26–v7.27 Engineering Amendment

**Date:** 4 December 2026  
**Active branch:** `current/v6.2/`  
**Scope:** repeatability artifact auditing, direct-adapter provenance binding, lifecycle failure recovery, and exact comparator-panel roster checks.

## v7.26 — Repeatability and recovery

- Added `repeatability_audit_v726.py`, which computes a canonical SHA-256 signature over declared run identity, native work counters, and JSON-canonicalized output.
- Timing, CPU, GPU, and memory measurements are explicitly excluded from deterministic signatures because they are volatile measurements.
- The comparison reports seed/manifest identity mismatches separately from output/counter differences.
- Added optional `execution_context` binding to `run_validated_direct_adapter`. When supplied, condition, budget, test-seed block and manifest, evaluation-world manifest, hardware/software fingerprints, and algorithm seed must match the returned `ResourceRecord`.
- Added process-level lifecycle failure tests: a failed later phase preserves prior diagnostic outputs and prevents subsequent phases from running; timeout paths return no successful aggregate record.

**Interpretation limit:** matching two artifact signatures is a deterministic artifact comparison, not independent replication, statistical reproducibility, or cross-platform determinism. Context binding is opt-in for direct adapter calls.

## v7.27 — Comparator roster completeness

- Extended `audit_matched_comparison` with optional `expected_method_ids`.
- When supplied, the audit rejects missing or unexpected methods and duplicate/empty expected rosters.
- The output records the expected method roster and whether the roster is complete.
- `minimum_methods` now fails closed unless it is a non-boolean integer >= 2.

**Interpretation limit:** exact roster completion does not prove algorithmic canonicality, cost-model validity, or confirmatory status. Existing budget, test-seed, world-manifest, hardware/software, measurement-provenance, native-unit, and cap checks remain in force.

## Validation

- Repeatability, direct-adapter context, and resource/comparator accounting tests: **49 passed**.
- Isolated lifecycle process/failure tests: **5 passed**.
- Pipeline, evaluation-contract, preflight, and entrypoint-preflight tests: **36 passed**.
- Resource-sampling and workload instrumentation tests: **12 passed**.
- Contract-bound comparator panel audit tests: **5 passed**.
- `compileall`: passed.
- AST: 212 Python files, zero parse errors.
- JSON: 1,275 files, zero parse errors.
- Full integrated suite in one invocation: **not run / not verified**.

No confirmatory seeds, experiments, tuning campaign, or gate promotion were performed. Historical P0–P11, Track A, Track B v1–v4, and frozen Track B v4 confirmatory evidence remain unchanged.
