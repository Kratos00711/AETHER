# AETHER v9.00 — BBRL Pipeline Integration and 12-Task Batch

**Parent:** v8.99  
**Active branch:** `current/v6.2`  
**Date:** 2026-12-05  
**Scope:** integrate the v8.99 whole-phase budget runner into a fail-closed sequential BBRL phase orchestrator; validate real native CLI behavior; preserve all previous pilot evidence.

## Completed task ledger

1. Added `src/aether_v6/bbrl_budget_pipeline_v900.py`, a sequential BBRL phase orchestrator.
2. Reused the v8.99 whole-phase subprocess runner; no duplicate timeout implementation was introduced.
3. Added per-phase budget overrides while retaining a documented default budget.
4. Added unique phase-name and argv schema validation.
5. Added fail-fast behavior: the first timeout, nonzero exit, or missing required output stops later phases.
6. Added expected-output existence, byte-size, and SHA-256 verification.
7. Added one JSON record per phase, retaining diagnostic stdout/stderr and runner metadata.
8. Added a pipeline summary with requested/executed phase counts and explicit downstream analysis admission/rejection.
9. Added regression coverage for successful multi-phase execution, timeout, nonzero exit, missing output, output hashing, logs, duplicate names, empty argv, malformed output declarations, invalid budgets, overrides, and empty pipelines.
10. Ran native `BBRL-DDS --help`: exit 0, completed in 0.00337 s, admitted as a successful preflight phase.
11. Ran native `BBRL-zlib --help` with a 0.5 s cap: timed out at 0.566157 s and was marked invalid; subsequent phases were not admitted. This is a CLI preflight timeout, not a valid zlib usage test.
12. Captured SHA-256 and size provenance for both native binaries; details are in `external_evidence/BBRL/native_pilot_v897/v900_preflight/PIPELINE_SUMMARY.json`.

## Validation

Focused suite:

```bash
python -m pytest -q tests -k 'bbrl or fdm or budgeted_subprocess_v899'
```

**Result: 366 passed, 910 deselected in 16.57 s.**

New v9.00 tests alone: 12 passed as part of the 17-test v8.99/v9.00 focused module check.

## Native preflight interpretation

- `BBRL-DDS --help` exited successfully and confirms the integrated runner can execute a real native binary.
- `BBRL-zlib --help` did not return within the deliberately short 0.5 s cap. The wrapper terminated it and rejected the phase. Do not describe this as a zlib functional test or a zlib defect: `--help` may not be a supported command for this utility.
- The v9.00 pipeline is an orchestration gate. It does not itself prove correctness of decompression, learning, experiment execution, or result parsing.
- Budgets are per whole subprocess phase, not per decision and not a shared aggregate compute budget unless an explicit higher-level total budget is separately enforced.

## Comparison protocol freeze — readiness only

The confirmatory BEB-vs-BFS3 experiment remains **not authorized**. Before confirmatory runs, freeze: benchmark/MDP identities, prior pairing, random seeds, parameter-selection rule, phase budgets, warm-up policy, run order, repetitions, outcome parsing, exclusion rules, primary endpoint, multiplicity policy, confidence intervals, and stopping rule. Keep v8.96 BEB and v8.97 BFS3 pilot settings as descriptive anchors only. Do not tune parameters against the confirmatory test set.

## Preserved blockers

- No fair BEB-vs-BFS3 head-to-head has been run.
- No full 500-MDP paper reproduction has been completed.
- S3 paired Z-test notation ambiguity remains open.
- F6 formula generation remains incomplete.
- GAP-06 safe-simulations protocol discrepancy remains open.
- The current runtime's shared cgroup memory counter is not per-run evidence.
- Frozen P0–P11 and Track A evidence remains unchanged; `current/v6.2` remains active.

**Evidence upload reminder:** no new uploads required. BBRL source, main paper, and official S1–S3 supplements are integrated.
