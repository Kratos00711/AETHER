# AETHER v6.76 — Phase-Aware Resource Accounting Implementation

**Date:** 3 December 2026  
**Base:** v6.75 audit checkpoint  
**Active branch:** `current/v6.2`  
**Type:** Instrumentation and contract implementation; no scientific experiment

## Implemented

### 1. Explicit phase-labelled isolated measurement

`measure_isolated_command` now requires an explicit `phase` argument. Supported phases are setup, training, tuning, inference, environment, scoring, validation, test, and logging. Only the selected component-time field is populated; the command's measured wall time remains available as its isolated-command end-to-end duration. The API no longer silently defaults every command to inference.

### 2. Distinct validation and held-out test durations

`ResourceRecord` now includes `validation_seconds` and `test_seconds`. Resource validation checks the sum of all observed phase components against end-to-end wall time, even when a record contains only a subset of phase measurements. BMPS protocol instrumentation now preserves training, shortlist-validation, held-out-test, and residual tuning/orchestration time separately instead of merging validation and test into scoring time.

### 3. POSIX process-group timeout cleanup

The isolated worker starts the command in a dedicated POSIX session. On timeout, it sends SIGTERM to the command process group, waits briefly, and escalates to SIGKILL if needed. The outer safety-timeout path also attempts process-group cleanup using the command PID file. This covers ordinary descendants that remain in the command's process group; processes that deliberately detach or create a new session can remain outside the guarantee. Non-POSIX platforms retain direct-child termination and are explicitly not represented as process-tree cleanup.

### 4. Measurement provenance

The result now reports CPU measurement provenance (`rusage_direct_child_cpu` or unavailable), actual RSS source (sampled process-tree sum versus direct-child `ru_maxrss` fallback), and GPU status (`not_requested`, unavailable, or sampled NVML allocations). Direct-child CPU is not described as process-tree CPU. Missing values remain `None`.

### 5. Strict phase-record aggregation

Added `aggregate_phase_records`:
- Requires each input to identify exactly one measured phase-time component.
- Requires identical method, condition, budget mode, seed/world manifests, hardware/software fingerprints, algorithm seed, and native-work-unit identity.
- Requires an independently measured `pipeline_wall_seconds`; it never derives whole-pipeline wall time by summing isolated process durations.
- Sums native/count fields only when explicitly declared additive and measured in every phase; single-phase counts require explicit declaration.
- Preserves unknown count/time/memory measurements as `None` rather than converting them to zero.
- Aggregates CPU/GPU seconds only when every phase measurement exists; peak RSS/GPU memory use the maximum only when every phase has a measurement.

### 6. Native-unit cap guard completion

The matched-comparison preflight now recognizes all method-specific count dimensions (training environment steps/episodes, validation episodes, posterior draws, GP objective evaluations, DP states, inference actions, search simulations/nodes, and native work count). It evaluates both required fields and cap fields before deciding whether homogeneous native-work units are required. This closes a v6.72 gap where a method-specific cap could bypass the heterogeneous-unit guard.

## Validation

- Focused resource/instrumentation suite: **53 passed** across six modules.
- Included process-group timeout descendant test, phase-label tests, strict aggregation tests, and heterogeneous-native-unit cap test.
- Python `compileall` over `src`, `tests`, and `experiments`: passed.
- AST parse: **161 Python files passed**.
- JSON parse: **1,257 package JSON files passed**.
- Full integrated suite: **NOT RUN / NOT VERIFIED**.

## Interpretation and limits

These tests validate software contracts and synthetic adversarial cases only. They do not demonstrate real baseline resource parity, canonical algorithm fidelity, benchmark performance, causal utility, or publication readiness. Sampled RSS remains sampling-interval dependent. NVML GPU allocation sampling is per selected device and matching PIDs, not a complete device-level accounting of shared allocations. POSIX process-group cleanup does not guarantee termination of deliberately detached descendants. CPU usage remains direct-child usage as reported by `RUSAGE_CHILDREN`, not a full process-tree sum.

No paper-scale runs, DQN 5M-step training, horizon-25 exact-DP sweep, new seeds, confirmatory experiments, or gate promotions were performed.
