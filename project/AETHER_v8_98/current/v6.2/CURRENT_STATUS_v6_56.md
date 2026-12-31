# AETHER v6.56 — Integrated Workspace Status

**Active line:** `current/v6.2`  
**Latest increment:** v6.56 — Raw-Data Recovery Audit and Episode-Capture Proposal  
**Date:** 3 December 2026

## Work completed
- Audited the complete v6.55 workspace for v6.49 raw-data artifacts.
- Re-verified/loaded the v6.44 checkpoint source: 1,152 checkpoint units, 36,864 candidate records, 36,864 frozen policy maps and 9,216 candidate/run groups.
- Confirmed that v6.49 full and 128-episode pilot JSONs contain aggregate condition summaries only; no 9,216 run-level rows, OOF prediction rows or episode reward vectors are persisted.
- Confirmed the v6.49 evaluator returns summary statistics and terminal-arm indices but discards per-episode rewards. The historical evaluator and experiment results were not modified.
- Established that v6.48's 9,216 records have a different outcome (oracle action mismatch) and cannot substitute for v6.49 realized rewards.
- Added a versioned episode-level evaluation primitive and streaming gzip JSONL writer with SQLite uniqueness/pairing checks and SHA-256 manifests.
- Added an approval-ready *proposal* for future data capture. It is not a frozen protocol or permission to execute.

## Validation
- Checkpoint verification/load: 1,152 units; 36,864 candidates; 36,864 policies.
- New capture/evaluator and selected prior regression tests: 34 passed.
- Broader selected UCT/protocol regression group: 65 passed.
- Python compilation: passed. Full integrated suite: NOT RUN / NOT VERIFIED.
- No actual new episode records were generated; writer tests use synthetic fixtures only.

## Scientific interpretation
The v6.49 raw run-level and episode-level outcome data are not recoverable from the integrated artifacts without rerunning 18,874,368 policy-evaluation episodes. No such replay was performed. v6.44 checkpoint inputs remain intact but do not contain v6.49 evaluation outcomes. No new scientific evidence is added.

## Open research findings
RT-03 pooled/separate context model, RT-04 equal-resource comparator, RT-05 leaf-level precision, RT-06 primary estimand/multiplicity, and RT-08 causal/intervention claims remain OPEN. Full-pipeline bootstrap refitting uncertainty remains outstanding.

## Experiment restrictions
No new worlds, UCT searches, evaluation episodes, confirmatory seeds or runs. No exploration coefficient selection/change. Historical evidence and v6.44/v6.49 result files unchanged.

## Gate state
G0 OPEN; G1 NOT PASSED; G2 OPEN/incomplete; G3 OPEN/not demonstrated; G4 OPEN / NOT PASSED; G5 OPEN/incomplete; G6 NOT FROZEN.
