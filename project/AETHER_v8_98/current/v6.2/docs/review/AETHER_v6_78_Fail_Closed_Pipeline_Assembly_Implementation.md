# AETHER v6.78 — Fail-Closed Pipeline Assembly Implementation

**Date:** 3 December 2026  
**Branch:** `current/v6.2` (active directory retained)  
**Base:** v6.77 audit / v6.76 full-workspace checkpoint  
**Classification:** software-contract implementation and synthetic tests; not benchmark evidence

## Changes implemented

### 1. New pipeline assembly module

Added `src/aether_v6/pipeline_assembly_v678.py` with:

- `PipelinePhase`: phase name, `ResourceRecord`, and start/end offsets on a shared monotonic pipeline clock.
- `PipelineRecorder`: sequential callable wrapper that times setup/training/tuning/inference/environment/scoring/validation/test/logging phases, records CPU process time and caller-supplied native counters, and builds phase intervals.
- `assemble_pipeline_record`: fail-closed assembly using an independently measured whole-pipeline wall duration.

The assembly boundary now rejects:

- missing required phases;
- unsupported or mislabeled phase records;
- phase intervals inconsistent with their recorded durations;
- overlapping/concurrent phase intervals;
- phase intervals extending beyond whole-pipeline wall time;
- missing seed/world/algorithm provenance;
- inconsistent method/condition/budget/hardware/software identity;
- missing caller-declared required resource fields.

Repeated phase names are allowed for sequential repeated batches. Concurrent phase execution is deliberately unsupported by this contract; it must use a separate concurrency-aware accounting model rather than being silently summed.

The assembler reports `unallocated_wall_seconds` as the difference between independently measured pipeline wall time and the sum of sequential phase durations. It is an unallocated residual (gaps/orchestration not separately attributed), not a separately sampled phase measurement.

### 2. Native-work aggregation repair

`aggregate_phase_records` no longer requires every phase record to repeat the native-work-unit label. It preserves one consistent unit when a native counter is measured in exactly one declared phase, while still rejecting conflicting units and enforcing explicit additive/single-phase count declarations. This supports truthful sparse phase measurements without converting unknown counters to zero.

### 3. Explicit phase assignment in in-process baseline adapters

The private baseline `_record` helper now requires a phase argument. All decision/search adapters explicitly label inference; DQN training explicitly labels training. The DQN training record now populates `training_seconds` and leaves `inference_seconds` unknown.

### 4. Tests

Added `tests/test_pipeline_assembly_v678.py` for complete sequential assembly, missing-phase rejection, overlap rejection, interval mismatch, out-of-pipeline intervals, missing provenance, missing required measurements, identity mismatch, real `PipelineRecorder` use, invalid counter aliases and double-finish protection.

## Validation

- Focused resource/instrumentation regression suite: **62 passed** across the new assembly tests and the existing resource accounting, baseline instrumentation, workload instrumentation, BMPS tuning, and isolated harness tests.
- Full suite attempt with `PYTHONPATH=src:.`: progressed to approximately 64% before the 300-second execution timeout; no final summary was produced. **Full integrated suite is NOT VERIFIED.**
- Initial full-suite invocation with `PYTHONPATH=src` failed collection for two tests importing `experiments`; rerun with repository root on `PYTHONPATH` resolved collection, but timed out later.
- No benchmark-scale experiments, DQN 5M-step training, h=25 exact-DP sweep, fresh confirmatory seeds, or confirmatory experiments were run.

## Important remaining limitation

This implementation supplies a common recorder/assembly interface, but it does **not** retroactively wire all 33 existing experiment scripts to it. v6.77 found no direct instrumentation imports in those scripts. Until each comparator's actual setup, tuning, training, validation, test, scoring and logging path is wrapped and tested, no existing experiment result should be represented as a fully measured pipeline. The BMPS dedicated wrapper remains a special-case path with its documented serial-call assumption.

## Gate and evidence status

No gate promotion. G0 remains OPEN; G1 NOT PASSED; G2 OPEN/incomplete; G3 OPEN/not demonstrated; G4 OPEN/not passed; G5 OPEN/incomplete; G6 NOT FROZEN. The tests above establish software-contract behavior only, not scientific validity, baseline fidelity, resource parity, or confirmatory evidence.
