# AETHER v7.29 Engineering Amendment

**Date:** 4 December 2026  
**Active branch:** `current/v6.2`  
**Parent checkpoint:** v7.28

## 1. Whole-adapter isolation moved from fork to spawn

`run_isolated_comparator` now uses the multiprocessing `spawn` context. A trusted development callable is serialized with `cloudpickle` (maximum serialized callable size 64 MiB), deserialized inside the child, and invoked there. Results use the existing checksummed worker-result envelope with its 256 MiB output and 4 MiB record limits. The parent drains the result pipe while the child is alive, enforces timeout cleanup, validates complete execution-context identity, and audits the completed record against any supplied draft contract.

This removes inherited parent-thread/CUDA state from this execution boundary and removes the POSIX-fork requirement. It does **not** guarantee every captured model object can be serialized; unsupported callables fail before worker launch. `cloudpickle` is now an explicit runtime requirement for this wrapper. Spawn startup remains part of outer wall time. This is not GPU determinism evidence.

## 2. Contract propagation coverage

Added source-structure regression checks for direct family entrypoints: bandit, VOC, BMPS custom lifecycle, BAMCP, UCT, Exact-DP, and DQN lifecycle. Each must accept an evaluation contract and forward it to the generic completed-record audit or call the direct audit. Isolated family execution continues to audit every completed record after the spawn boundary. The new tests verify wiring, not the scientific validity of any contract or comparator implementation.

## 3. RNG-bearing experiment source review

Reviewed all 15 RNG-bearing experiment scripts surfaced by the v7.28 static inventory. The review distinguishes:

- 2 synthetic calibration scripts;
- 7 post-hoc resampling/association analyses;
- 1 post-hoc model/resampling analysis;
- 1 post-hoc oracle reanalysis;
- 1 post-hoc precision-planning script;
- 2 actual development UCT search replays (`v6.38`, `v6.40`);
- 1 development realized-return evaluation that creates fresh seeded evaluation draws (`v6.49`).

The source-level classifications and SHA-256 hashes are in `diagnostics/experiment_rng_source_review_v729.json`. In particular, the two search replays and the v6.49 realized-return evaluation are **not** post-hoc-only scripts. The source audit does not execute scripts, prove runtime reachability, validate seed consumption, or authorize confirmatory use.

## 4. Explicit converted-work records for heterogeneous native units

Added `aether.converted-work.v1` support to contract-bound panel auditing. For heterogeneous native work units under `equal_simulation` or `joint_cap`, the panel must supply a reviewed record that:

- identifies one shared contract `cost_model_id`;
- names a common work unit;
- contains an exact method roster and each method's native unit;
- supplies positive integer rational conversion factors and per-method evidence SHA-256 digests;
- records reviewer, timezone-aware review timestamp, review basis, and an independence statement;
- converts each observed integer native count to an exact integer common count (fractional results fail closed).

The converted count is used only for the shared `native_work_count` cap. Original per-method native units and counts remain visible and unchanged in the audit output. The validator checks schema, roster, arithmetic, digest shape, and contract linkage; it **cannot verify** that the reviewer is genuinely independent or that the calibration evidence justifies the conversion. Such panels remain development eligibility only and require external review before any scientific interpretation.

## 5. Validation and scientific boundaries

Targeted v7.29 tests cover spawn whole-adapter execution, timeout/failure cleanup, complete run identity, contract propagation wiring, converted-work validation, exact integer conversion, and fail-closed roster checks. The full integrated suite completed: **676 passed, 0 failed, 0 skipped**, one existing scikit-learn Gaussian-process convergence warning, 132.63 seconds across 105 test files. The 12 POSIX fork deprecation warnings from v7.28 are absent.

No confirmatory seeds, confirmatory experiments, parameter tuning, gate promotions, or manuscript drafting were performed. Track B v4 remains frozen; Track A and historical P0–P11 materials remain unchanged. G0–G6 retain their existing status unless the completed validation audit supplies new evidence, which this engineering batch does not.
