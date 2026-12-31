# AETHER v6.54 — Continuation State

**Last updated:** 3 December 2026  
**Active increment:** v6.54 — Nested Grouped-CV Pipeline Integration  
**Base:** Complete v6.53 integrated workspace; all historical evidence retained.

## Resume sequence
1. Read root `CURRENT_STATUS_v6_54.md` and this continuation state.
2. Read `docs/AETHER_v6_54_Nested_Grouped_CV_Pipeline_Integration.md`.
3. Inspect `src/aether_v6/nested_grouped_cv_v654.py` and `tests/test_nested_grouped_cv_v654.py`.
4. Re-read `docs/review/AETHER_v6_53_Internal_Adversarial_Protocol_Audit.md` for unresolved RT-01–RT-08.
5. Before real-data integration, finalize RT-03 context model, RT-04 equal-resource comparator, RT-05 precision budget, and RT-06 estimand/multiplicity hierarchy.

## Current position
- Nested grouped-CV utility implemented with source-world grouping in outer and inner folds.
- Preprocessing fit-isolation verified using a recording transformer inside sklearn Pipeline.
- Bootstrap draw IDs are provenance only; source-world IDs remain the grouping key.
- OOF predictions, fold audit, and deterministic row-level fold manifest are returned.
- New tests: 6 passed; combined targeted suite: 34 passed.
- Python compilation passed.
- Full integrated suite NOT RUN / NOT VERIFIED.
- No actual AETHER held-out or confirmatory data was used.

## Gate state
G0 OPEN; G1 NOT PASSED; G2 OPEN/incomplete; G3 OPEN/not demonstrated; G4 OPEN/NOT PASSED; G5 OPEN/incomplete; G6 NOT FROZEN.

## Restrictions
No new worlds, UCT searches, evaluation episodes, confirmatory seeds, or confirmatory runs. No exploration coefficient selection/change. No historical P0–P11, Track A, Track B, or v6.44–v6.53 evidence overwritten. Preserve the complete integrated project in every release.

## Next action
Connect the generic runner to the actual AETHER analysis input schema only after the estimand/modeling choices are resolved. Add schema-level integration tests, freeze preprocessing and missing-data rules, and define full-pipeline bootstrap uncertainty. Do not generate confirmatory seeds or claim a gate pass.
