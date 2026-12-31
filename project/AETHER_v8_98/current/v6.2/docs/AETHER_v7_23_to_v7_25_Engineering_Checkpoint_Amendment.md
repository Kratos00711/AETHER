# AETHER v7.23–v7.25 Engineering Checkpoint Amendment

## Scope
This batch advances the engineering roadmap through three checkpoints. It does not modify scientific hypotheses, confirmatory datasets, preregistered seeds, or frozen Track B v4 evidence.

## v7.23 — Durable diagnostics
A new per-file test runner records atomic checkpoints after every test file and supports resuming interrupted batches. Child pytest processes inherit the project source path. Each file receives a bounded timeout and a separate process group on POSIX. The runner records pass/fail/timeout separately and reports slowest files.

## v7.24 — Profiling and discovery
All 100 test files present at the start of this checkpoint were run individually: 100 passed, 0 failed, 0 timed out, with 613 passing tests reported in captured pytest output. The profile is retained in `diagnostics/test_diagnostics_v724.json`. The slowest files are repeatability-all-families (28.498 s), IDS high precision (23.547 s), spawn family parity (18.867 s), partial search graph (12.421 s), and VOC quadrature reference (12.369 s).

A static AST inventory scanned 69 Python files under `src/aether_v6` and `tools`; 45 contained seed/experiment/CLI signals and zero had parse errors. This is a candidate list for manual tracing, not proof of exhaustive confirmatory launcher coverage.

## v7.25 — Lifecycle and execution preflight
Direct family pipeline calls can be wrapped with `run_validated_direct_adapter`, which validates output shape, ResourceRecord, and required phase fields. `run_isolated_lifecycle` now accepts the development evaluation contract and rejects confirmatory stage before creating output directories or launching phase commands. This preserves the explicit rule that draft contracts cannot authorize confirmatory runs.

## Validation and limits
The focused regression group passed 32 tests; compileall passed; AST parsed 173 Python files without errors. The v7.24 partition run was not one integrated pytest invocation, so cross-file order/shared-state behavior remains unverified. Direct adapter lifecycle validation is opt-in; static inventory is not exhaustive proof. No new scientific results or gate promotions are claimed.
