# AETHER v6.69 — Isolated resource measurement and BMPS tuning instrumentation

**Date:** 3 December 2026  
**Base:** complete v6.68 integrated workspace  
**Active line:** `current/v6.2`

## Scope

This increment adds (1) a fresh-worker subprocess harness for direct-child wall time, CPU time and peak RSS where the platform exposes POSIX `resource.getrusage`, and (2) counters/timing for the BMPS GP-BO tuning function and the budget-separated multi-option protocol. It is instrumentation only; it does not execute the paper-scale grid or create scientific evidence.

## Isolated subprocess contract

`src/aether_v6/isolated_resource_harness_v669.py` starts a new Python worker, which runs the requested argv as its sole direct child with `shell=False`. The worker reads `RUSAGE_CHILDREN` after completion. On Linux/BSD, `ru_maxrss` is converted from KiB to bytes; on macOS it is treated as bytes. CPU seconds are child user plus system CPU time. Parent-observed wall time includes worker startup and is therefore a conservative end-to-end measure. stdout and stderr are retained as files.

Limitations:
- Peak RSS is the direct command child's OS-reported maximum, not container-wide memory and not a sum across detached descendants.
- Detached descendants are not guaranteed to be included; commands should not daemonize or detach subprocesses.
- GPU memory remains `None`; this harness does not poll NVML, CUDA, ROCm, or framework allocators.
- Windows platforms without `resource` return missing CPU/RSS measurements rather than fabricated values.
- A timeout is explicit in `IsolatedProcessResult`; callers must check `succeeded` before treating outputs as valid.

## BMPS BO and protocol accounting

`src/aether_v6/bmps_tuning_instrumentation_v669.py` adds:

- `measure_bmps_bo_tuning`: counts evaluated weight-vector objectives, all development episodes across those objectives, computation/STOP decisions, and scalar Beta feature variates. It labels the entire tuning call as `tuning_seconds`.
- `measure_bmps_budget_protocol`: instruments the staged protocol in its execution order and records BO training episodes, shortlist validation episodes, held-out test episodes, objective evaluations, feature-MC variates, decision counts, and phase timings. Episode evaluation time is separated from a residual orchestration/GP-proposal `tuning_seconds` measure.

The BMPS wrappers temporarily instrument module-global episode-runner references under a process-local lock and restore them in `finally`. They must not be used concurrently with other BMPS execution in threads in the same process. The residual tuning time includes orchestration and GP fitting/acquisition overhead; it is not a separately profiled GP-only measurement.

## Scientific/protocol boundaries

- The Callaway et al. shortlist wording remains ambiguous: per-candidate and pooled-total variants are both preserved.
- The current GP/EI implementation remains an AETHER-declared variant, not author settings.
- Exact discrete cost levels remain unresolved.
- Resource records are not proof of resource equivalence across unlike operations.
- No benchmark, paper-scale BMPS run, DQN training, h=25 DP sweep, confirmatory seed, or confirmatory experiment was performed.

## Validation

Targeted validation: **43 passed** across the new isolated-process and BMPS tuning instrumentation tests plus v6.64 resource accounting, v6.66 execution preflight, v6.67 DP feasibility and v6.68 adapter regression suites. Full integrated suite: **NOT RUN / NOT VERIFIED**.

No gate promotion. G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.
