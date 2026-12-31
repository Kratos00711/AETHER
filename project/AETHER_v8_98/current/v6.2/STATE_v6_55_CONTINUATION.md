# AETHER v6.55 — Continuation State

**Last updated:** 3 December 2026  
**Active increment:** v6.55 — v6.49 Run-Level Schema Audit and Nested-CV Adapter  
**Base:** Complete v6.54 integrated workspace; historical evidence preserved.

## Resume sequence
1. Read root `CURRENT_STATUS_v6_55.md` and this file.
2. Read `docs/AETHER_v6_55_v649_Schema_Audit_and_Nested_CV_Adapter.md`.
3. Inspect `src/aether_v6/v649_analysis_schema_v655.py` and `tests/test_v649_analysis_schema_v655.py`.
4. Keep v6.49 raw-data absence explicit: the aggregate JSON does not contain its 9,216 run-level rows or row-level predictions.
5. Obtain original run-level records if retained externally; validate them with `adapt_v649_run_records` and `validate_v649_run_records` before any model analysis.
6. Resolve RT-03/RT-04/RT-05/RT-06 from a prespecified estimand and resource/precision design, not by selecting whichever model gives favorable held-out outcomes.

## Current position
- Exact v6.49 in-memory `result_rows` schema audited.
- Added explicit raw-row adapter and strict schema validator.
- Added wrapper for nested grouped-CV by fixed v6.49 condition cell, source-world grouping only.
- Synthetic fixture tests exercise schema and nested-CV path.
- No actual persisted v6.49 raw run-level table found in the workspace.
- Combined targeted suite: 34 passed; Python compilation passed. Full integrated suite: NOT RUN / NOT VERIFIED.
- No new evaluation episodes, UCT searches, worlds, seeds, or confirmatory runs.

## Gate state
G0 OPEN; G1 NOT PASSED; G2 OPEN/incomplete; G3 OPEN/not demonstrated; G4 OPEN/NOT PASSED; G5 OPEN/incomplete; G6 NOT FROZEN.

## Restrictions
No confirmatory seeds/runs. No exploration coefficient selection/change. Do not reconstruct historical episode-level or run-level records from aggregates. Do not overwrite historical P0–P11, Track A, Track B, or v6.44–v6.54 evidence. Preserve the complete integrated workspace in every release.

## Next action
Recover original v6.49 run-level records if they exist outside this workspace. If unavailable, write a separate approval-ready development data-collection proposal that specifies raw logging and resource constraints; do not launch it or generate confirmatory data. Finalize estimand/context pooling, comparator, precision, and multiplicity decisions before confirmatory access.
