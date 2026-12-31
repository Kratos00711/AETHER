# AETHER v6.55 — Integrated Workspace Status

**Active line:** `current/v6.2`  
**Latest increment:** v6.55 — v6.49 Run-Level Schema Audit and Nested-CV Adapter  
**Date:** 3 December 2026

## Work completed
- Audited the exact in-memory row-level schema constructed by v6.49.
- Confirmed that the checked-in v6.49 aggregate JSON does not persist the 9,216 run-level rows or row-level OOF predictions.
- Added `v649_analysis_schema_v655.py`: explicit field adapter, strict provenance/numeric/balance validation, and a nested grouped-CV adapter per fixed `(depth, reward_model, exploration)` cell.
- Added synthetic-fixture tests for schema adaptation, aggregate rejection, duplicate/unbalanced data rejection, finite/range checks, and nested grouped-CV OOF/fold audit.
- Documented RT-03 through RT-06 as scientifically unresolved; did not silently choose pooling, comparator, precision, or estimand rules.

## Validation
- v6.55 schema/adapter tests: 7 passed.
- Combined targeted regression suite: 34 passed.
- Python compilation: passed. Full integrated suite: NOT RUN / NOT VERIFIED.
- No real v6.49 row-level dataset was available; only synthetic fixtures exercised the adapter.

## Scientific interpretation
Development infrastructure only. The historical v6.49 macro-average remains descriptive and conditional on fitted CV models. No new scientific evidence is added. Full-pipeline bootstrap uncertainty including model refitting remains outstanding. RT-03/RT-04/RT-05/RT-06/RT-08 remain open.

## Experiment restrictions
No new worlds, UCT searches, evaluation episodes, confirmatory seeds, or confirmatory runs. No exploration coefficient selection/change. No historical evidence overwritten.

## Gate state
G0 OPEN; G1 NOT PASSED; G2 OPEN/incomplete; G3 OPEN/not demonstrated; G4 OPEN / NOT PASSED; G5 OPEN/incomplete; G6 NOT FROZEN.
