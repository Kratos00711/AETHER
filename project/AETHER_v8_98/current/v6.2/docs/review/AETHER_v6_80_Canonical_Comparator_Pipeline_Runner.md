# AETHER v6.80 — Canonical Comparator Pipeline Runner

**Date:** 3 December 2026  
**Branch:** `current/v6.2` (active directory retained)  
**Base:** v6.78 full integrated workspace; v6.79 audit  
**Classification:** software orchestration implementation and synthetic/unit validation. No benchmark-scale, development pilot, new-seed, or confirmatory experiment was run.

## 1. Objective

Implement the v6.79 recommendation without bulk-editing the 33 diagnostic/reanalysis scripts or modifying historical evidence. The shared runner must execute caller-supplied comparator phases, extract method-native counters from actual returned values, measure each phase and the whole pipeline independently, and return a complete record only if the declared phase plan and provenance are satisfied.

## 2. Implementation

Added `src/aether_v6/comparator_pipeline_v680.py` with:

- `PhaseMeasurement`: validated post-call counters, test-episode count, native-work unit/count pair, and notes.
- `PhaseCall`: ordered callable phase plus result-to-measurement extractor.
- `PipelinePlan`: explicit required phases, additive count fields, single-phase count fields, and required resource fields.
- `run_comparator_pipeline`: one sequential execution boundary using the v6.78 `PipelinePhase` and `assemble_pipeline_record` contract.

### Execution semantics

1. The runner starts one monotonic pipeline clock before the first phase.
2. Each callback is timed separately with `perf_counter`; process CPU is measured with `process_time` around the callback.
3. The post-call extractor reads counters from the returned result. Extractor overhead remains in end-to-end wall time and is not mislabelled as algorithm phase time.
4. Each phase becomes a provenance-bound `ResourceRecord` and a `PipelinePhase` interval.
5. The independently measured whole-pipeline duration is passed to fail-closed assembly.
6. Missing required phases, overlapping intervals, identity mismatch, native-unit mismatch, absent required measurements, invalid counts, and ambiguous repeated counters reject assembly.
7. Repeated count fields require explicit additive policy; additive counts must be observed in every phase record. This deliberately strict rule prevents unobserved phases from being silently treated as zero.
8. A phase or measurement-extractor exception propagates. No successful assembled record is returned for an incomplete pipeline.
9. RSS/GPU measurements remain null unless measured elsewhere. In-process CPU is process CPU, not direct-child/process-tree CPU.

### Comparator integration boundary

The runner is callback-based: existing method implementations remain in their existing modules. A real `bandit_greedy` `select_action` call was exercised through the new runner in a unit integration test. The runner can similarly compose real VOC, BAMCP/UCT, BMPS, exact-DP, and DQN operations through their own phase callbacks and metric extractors.

The 33 top-level `experiments/*.py` files were not bulk-modified: the v6.79 audit established that they are a mixed set of diagnostic, audit, calibration, and reanalysis scripts, not 33 canonical benchmark launchers. No existing historical result or experiment script was rewritten.

## 3. Validation

### Focused suite

**74 passed** across eight modules:

- `tests/test_comparator_pipeline_v680.py` (11)
- `tests/test_pipeline_assembly_v678.py`
- `tests/test_baseline_instrumentation_v668.py`
- `tests/test_isolated_resource_harness_v669.py`
- `tests/test_bmps_tuning_instrumentation_v669.py`
- `tests/test_resource_sampling_and_workloads_v670.py`
- `tests/test_bmps_resource_accounting_v664.py`
- `tests/test_bmps_dp_resource_probe_v663.py`

New tests cover actual bandit-greedy execution, output-derived native counters, missing phases, callback exceptions, extractor failures, invalid counters, explicit additive-count policy, native-unit mismatch, unique test-episode attribution, and unknown memory/GPU measurements.

### Static validation

- `python -m compileall -q src tests experiments`: passed.
- AST parse: 165 Python files passed.
- JSON parse: 1,259 JSON files passed.

### Full integrated suite

Attempted `PYTHONPATH=src:. pytest -q` with a 600-second limit. It timed out at approximately 47% progress. **The full integrated suite is NOT VERIFIED.** The focused 74-test suite is the only passing test result claimed here.

## 4. Limitations and next work

- The common runner is implemented and one real comparator operation has been exercised through it; production benchmark orchestration for each comparator family is not yet integrated or audited end-to-end.
- Family-specific phase plans and output extractors still need to be authored and independently reviewed for each canonical benchmark protocol.
- The BMPS protocol wrapper's module-global patching/serial-use constraint remains.
- In-process CPU scope differs from isolated subprocess CPU; memory/GPU fields remain missing unless separately measured.
- No matched-resource parity result is established. No benchmark-scale run, new seed, confirmatory run, or gate promotion was performed.

## 5. Gate disposition

No gate changed: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

## 6. Conclusion

v6.80 supplies a reusable, fail-closed orchestration boundary that can turn actual method callbacks into complete phase-aware records. It does not yet prove that every canonical comparator has been integrated or that the methods are resource matched. The next step is family-specific integration and protocol review, not confirmatory experimentation.
