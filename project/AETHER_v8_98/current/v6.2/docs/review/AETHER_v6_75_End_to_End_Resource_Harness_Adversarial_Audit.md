# AETHER v6.75 — End-to-End Resource Harness Adversarial Audit

**Date:** 3 December 2026  
**Base:** v6.74 full integrated workspace  
**Branch:** `current/v6.2`  
**Type:** Audit-only; no source implementation changed in this increment

## Scope inspected

- `src/aether_v6/isolated_resource_harness_v669.py`
- `src/aether_v6/resource_sampling_v670.py`
- `src/aether_v6/bmps_resource_accounting_v664.py`
- `src/aether_v6/bmps_tuning_instrumentation_v669.py`
- `src/aether_v6/bmps_protocol.py`
- `src/aether_v6/baseline_instrumentation_v668.py`
- Existing isolated-harness, resource-sampling, and BMPS instrumentation tests

## Findings

### F1 — Isolated command phase is mislabeled (high)

`measure_isolated_command` writes the entire isolated-command wall duration into `inference_seconds` regardless of whether the command performs setup, training, tuning, validation, evaluation, or inference. This can misstate the phase allocation while still producing a plausible total wall-clock value. The harness needs an explicit phase contract and must populate only the corresponding component field.

### F2 — BMPS validation and held-out test time are merged (high)

`measure_bmps_budget_protocol` separately times training, shortlist validation, and final test calls, but stores validation plus test duration together in `scoring_seconds`. The record therefore loses a meaningful phase distinction despite retaining separate episode counts. Add distinct `validation_seconds` and `test_seconds` fields; preserve the residual tuning/orchestration duration separately.

### F3 — Timeout may leave spawned descendants alive (high)

The worker currently delegates to `subprocess.run(..., timeout=...)`. Its timeout handling terminates the direct command process, but it does not explicitly terminate the command's process group. A command that spawned descendants can leave those descendants running after the measured command has timed out. On POSIX, execute the command in a new session/process group and terminate that group on timeout. Document platform limitations and deliberately detached descendants.

### F4 — CPU and RSS measurement provenance is too coarse (medium)

`RUSAGE_CHILDREN` is a direct-child resource report, not a general process-tree CPU total. The code currently stores it in `cpu_seconds` without recording that scope. In addition, `rss_measurement_method` reports the sampler's configured capability even when the actual peak value fell back to the child's `ru_maxrss`. Record the actual measurement source separately and avoid describing direct-child CPU as process-tree CPU.

### F5 — No phase-record aggregation contract (high)

`ResourceRecord` is a single aggregate-per-method panel record, while isolated phase measurements produce separate command-level records. No helper currently combines phase records while preserving the distinction between summed phase durations and the externally measured full pipeline wall-clock duration. A safe aggregation helper must require an independently measured pipeline wall duration, verify matching method/condition/seed/world/hardware/software identities, preserve unknown values, and never infer missing counters as zero.

### F6 — Component-time schema cannot distinguish validation from test (medium)

`ResourceRecord` includes `scoring_seconds` but no separate `validation_seconds` or `test_seconds`. This prevents the BMPS stage timings from being represented faithfully and weakens phase-level accounting for other pipelines.

## Existing strengths retained

- argv execution uses `shell=False`.
- Missing optional psutil/NVML measurements remain `None`.
- Sampled process-tree RSS is explicitly a sampled peak, not an OS-exact high-water mark.
- GPU memory is sampled for matching PIDs on a selected device; no device/permission support is not silently converted to zero.
- Native work units remain method-specific and heterogeneous.
- BMPS tuning wrappers restore patched module globals in `finally` blocks and guard their use with a process-local lock.

### F7 — Native-unit guard omits several method-specific counters and caps (high)

The v6.72 preflight recognizes only a subset of native counter fields when deciding whether a comparison requires homogeneous native-work units. Fields such as `posterior_mc_draws`, `training_env_steps`, `training_episodes`, `candidate_validation_episodes`, and `gp_objective_evaluations` can be required or capped without triggering the heterogeneous-unit guard. The guard also needs to consider fields introduced through `ResourceCaps`, not only `required_fields`. This can allow a cross-family panel to impose a method-specific counter cap without declaring a common unit.

## Required v6.76 corrections

1. Add explicit isolated-command phase selection and separate validation/test time fields.
2. Use process-group-aware timeout cleanup on POSIX.
3. Record actual CPU/RSS/GPU measurement provenance.
4. Add strict phase-record aggregation requiring an externally measured whole-pipeline wall duration.
5. Update BMPS protocol instrumentation to retain training, shortlist-validation, held-out-test, and residual tuning time separately.
6. Add adversarial tests for phase misclassification, timeout descendants, aggregation identity mismatches, unknown-measurement preservation, and method-specific counter caps across heterogeneous native units.

## Limits

This audit did not execute benchmark-scale workloads, train DQN, run the h=25 exact-DP sweep, generate new seeds, or perform confirmatory experiments. It does not establish real-method resource parity or promote any research gate.
