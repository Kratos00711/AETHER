# AETHER v6.54 — Integrated Workspace Status

**Active line:** `current/v6.2`  
**Latest increment:** v6.54 — Nested Grouped-CV Pipeline Integration  
**Date:** 3 December 2026

## Work completed
- Added `nested_grouped_cv_v654.py`, an end-to-end nested grouped-CV runner using source-world IDs in both outer evaluation and inner model selection.
- Added source-world provenance validation that keeps bootstrap draw IDs distinct from grouping IDs.
- Added unique row provenance checks using `(bootstrap_draw_id, row_id)` when applicable.
- Added out-of-fold predictions, selected inner parameters, outer scores, fold audit records, and deterministic row-level fold manifest.
- Required learned preprocessing to live inside the supplied sklearn estimator/Pipeline so it is refitted only on each training partition.
- Added six synthetic-fixture tests, including a recording transformer that verifies preprocessing fit isolation.

## Validation
- New v6.54 tests: 6 passed.
- Combined targeted regression suite: **34 passed** (v6.52 protocol, v6.54 nested grouped-CV, and relevant v6.46–v6.49 tests).
- Python compilation: passed.
- Full integrated suite: NOT RUN / NOT VERIFIED.
- No performance/scale benchmark was run.

## Scientific interpretation
This is development software infrastructure only. It is not a run on AETHER's held-out or confirmatory dataset and adds no new scientific evidence. RT-01/RT-07 are further mitigated at utility level but remain open for integration into the real analysis schema and frozen protocol. RT-03/RT-04/RT-05/RT-06 remain unresolved. RT-02's historical v6.49 raw episode reward gap remains. RT-08 remains open for causal/operational claims.

## Experiment restrictions
No new worlds, UCT searches, evaluation episodes, confirmatory seeds, or confirmatory runs. No exploration coefficient selection/change. No historical evidence overwritten.

## Gate state
G0 OPEN; G1 NOT PASSED; G2 OPEN/incomplete; G3 OPEN/not demonstrated; G4 OPEN/NOT PASSED; G5 OPEN/incomplete; G6 NOT FROZEN.
