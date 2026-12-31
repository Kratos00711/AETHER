# AETHER v6.77 — Comparator Pipeline Coverage Audit

**Date:** 3 December 2026  
**Branch:** `current/v6.2` (active directory retained)  
**Base checkpoint:** v6.76 phase-aware resource accounting  
**Classification:** source-level audit; no benchmark or confirmatory execution

## Executive finding

The resource instrumentation helpers are not yet connected to the active comparator experiment scripts through a common end-to-end runner. The package has useful method-level adapters and a dedicated BMPS budget-protocol wrapper, but those are not evidence that every comparator's complete execution path is measured. Static inspection found **33 Python experiment scripts and zero direct imports of the resource-instrumentation modules from those scripts**.

A common pipeline-record assembly contract is therefore still missing at the execution boundary. v6.78 introduces that contract and a reusable recorder, but existing experiment scripts remain uninstrumented until deliberately integrated with it.

## Scope inspected

- `src/aether_v6/baseline_instrumentation_v668.py`
- `src/aether_v6/baseline_workload_instrumentation_v670.py`
- `src/aether_v6/bmps_tuning_instrumentation_v669.py`
- `src/aether_v6/isolated_resource_harness_v669.py`
- `src/aether_v6/bmps_resource_accounting_v664.py`
- `src/aether_v6/bmps_protocol.py`
- all top-level Python files under `experiments/`
- related resource and instrumentation tests

## Comparator coverage matrix

| Comparator family | Existing measurement surface | Pipeline coverage conclusion |
|---|---|---|
| Greedy / Thompson / IDS / V-IDS / KG | One-decision adapter; posterior/native counters and call wall/CPU | Decision-call only; setup, tuning, evaluation harness, environment, scoring and logging not assembled |
| BMPS multi-decision / episode / exact-DP | Individual-call adapters | Solver/episode call only; not a complete comparator pipeline |
| BMPS GP-BO tuning | Dedicated tuning adapter | Measures development tuning objective calls; not a complete held-out evaluation pipeline |
| BMPS separated budget protocol | Dedicated wrapper records training, shortlist validation, held-out test, residual tuning/orchestration, CPU and total wall | Best current phase coverage, but not integrated into experiment scripts; global monkeypatching requires the documented no-concurrent-uninstrumented-call assumption |
| Static / Dynamic VOC | One `tree.run` adapter; leaf-computation native unit | One policy run only; surrounding setup/evaluation/scoring/logging not assembled |
| BAMCP / finite-horizon UCT | One search-call adapter; simulations and expanded nodes | Search call only; rollout/environment/evaluation orchestration not assembled |
| DQN variant | Separate training and evaluation adapters | Training phase was mislabeled as inference; corrected in v6.78. Full setup/train/tune/test pipeline still not assembled |
| Generic isolated command | One explicit phase per subprocess record | Reusable phase primitive, but no active experiment script composes it into a complete comparator pipeline |

## Findings

### F77-1 — No common comparator orchestration entry point

The active package has 33 top-level Python experiment scripts. None directly imports the baseline instrumentation, workload instrumentation, BMPS tuning instrumentation, or isolated resource harness. Existing adapters are therefore helper-level capabilities rather than integrated measurements of those scripts.

**Impact:** per-call records cannot be promoted to complete end-to-end comparator records. End-to-end resource parity remains unproven.

### F77-2 — Phase aggregation did not establish phase coverage or chronology

`aggregate_phase_records` requires each supplied record to contain exactly one phase duration and accepts an independently measured pipeline wall time. It did not require an expected phase set, carry phase start/end offsets, or reject overlapping phase intervals. `ResourceRecord.validate` rejects the sum of phase durations when it exceeds pipeline wall time, but that alone cannot detect overlap when the sum remains below wall time.

**Impact:** missing phases and some double-counting/concurrency errors could pass assembly if callers supplied incomplete or overlapping records.

### F77-3 — DQN training phase was mislabeled

`measure_dqn_train` used the shared `_record` helper, which unconditionally populated `inference_seconds`. The adapter then added training counters but did not move elapsed time to `training_seconds`.

**Impact:** phase-level reports would misclassify DQN training cost.

### F77-4 — BMPS wrapper has a narrow concurrency contract

The BMPS instrumentation temporarily replaces module-global episode/evaluation functions under a process-local lock. Its docstring warns against concurrent uninstrumented BMPS calls. The lock coordinates instrumented wrappers only; it does not establish isolation from arbitrary callers. Training, validation and test durations are measured inside `_evaluate`; the residual of total wall time is assigned to tuning/orchestration.

**Impact:** use requires a serial, controlled execution context. The residual is not a separately sampled primitive; it is a residual accounting category.

### F77-5 — Process and in-process CPU measurements have different scopes

The isolated subprocess harness reports direct-child CPU where available and labels it accordingly. In-process adapters use `time.process_time`, which is process CPU time and does not constitute process-tree accounting for work delegated to external child processes.

**Impact:** these measurements must not be presented as interchangeable without an explicit scope statement.

## v6.77 disposition

Audit-only findings were carried into v6.78. No benchmark runs, new seeds, confirmatory data, or gate changes were performed. See `AETHER_v6_78_Fail_Closed_Pipeline_Assembly_Implementation.md` for the implementation and validation record.
