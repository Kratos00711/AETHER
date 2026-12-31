# AETHER v7.22 — Failure Containment and Test Diagnostics

**Date:** 4 December 2026  
**Active branch:** `current/v6.2`  
**Previous checkpoint:** v7.21

## Implemented

1. **Spawn worker cleanup is now unconditional.** The isolated runner terminates and reaps a live worker on every exceptional exit, including caller interruption and unexpected transport errors. It escalates from terminate to kill after a bounded grace period.
2. **Worker crash reporting is clearer.** EOF on the result pipe is converted into an explicit worker-exited-without-result error rather than leaking a raw `EOFError`.
3. **Failure injection coverage:** crash-before-result, timeout, malformed/checksum-invalid envelope, and parent-side `KeyboardInterrupt` cleanup. The existing 8 MiB result-pipe regression remains included.
4. **Bounded test diagnostic utility:** `tools/run_tests_bounded_v722.py` runs each test file in its own process group with a per-file deadline and emits machine-readable JSON. Timeout and failure remain distinct statuses; timeout is never a pass.

## Validation

- Focused spawn failure, large-payload, direct-entrypoint preflight, evaluation preflight, cost-model review and lifecycle registry tests: **31 passed**.
- The bounded runner's isolated smoke test on `test_baseline_instrumentation_v668.py`: **1 file passed** (15 tests).
- A sweep across all 99 test files did not complete within the outer execution window; output stopped after the first 10 files. No full-suite or all-files pass is claimed. The runner's broad sweep behavior needs additional diagnosis.
- Full integrated suite: **NOT VERIFIED**.
- No confirmatory seeds, confirmatory experiments, benchmark-scale runs, tuning, independent reproduction, or gate promotions.

## Scope and limitations

- Lifecycle phase validation remains enforced at the isolated-family dispatcher boundary. Direct pipeline callers are not yet universally wrapped; the implementation does not claim otherwise.
- A code search did not identify a single canonical confirmatory launcher/seed allocator among the current experiment scripts. Existing scripts are a mixture of audit, diagnostic, replication and reanalysis utilities. This is an inventory observation, not proof that every future execution path is safe. The draft contract remains development-only and cannot authorize confirmatory execution.
- POSIX process-group cleanup is tested in the current environment. Cross-platform worker cleanup behavior is not established.

## Scientific status — unchanged

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

Track B v4 confirmatory evidence and P0–P11 / Track A / Track B historical material remain frozen and unmodified. No paper-writing work was performed.

## Next engineering work

1. Diagnose why the 99-file bounded sweep stalls after its first ten files in the current execution environment; preserve per-file output and isolate test side effects.
2. Run the slow BMPS/DQN/VOC/BAMCP groups individually and profile actual runtime rather than relaxing deadlines.
3. Expand direct pipeline lifecycle enforcement only where a stable common return contract exists; otherwise document each family boundary precisely.
4. Complete a path-by-path audit of any future confirmatory launcher and seed source before creating or consuming confirmatory seeds.
