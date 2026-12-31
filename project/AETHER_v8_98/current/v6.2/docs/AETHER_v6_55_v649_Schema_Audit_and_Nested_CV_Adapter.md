# AETHER v6.55 — v6.49 Run-Level Schema Audit and Nested-CV Adapter

**Date:** 3 December 2026  
**Base:** Complete v6.54 integrated workspace  
**Classification:** Development infrastructure, schema audit, and synthetic-fixture tests only. No new scientific evidence or gate pass.

## Executive finding

The v6.49 experiment script defines a run-level record schema in memory, but the checked-in `results/dev/uct_realized_return_external_outcome_v6_49.json` contains only condition-level summaries and aggregate validation metadata. The script does not serialize its `result_rows` or row-level predictions. Therefore the original 9,216 run-level records and their row-level features/outcomes are not available as a persisted input table in this workspace. The aggregate JSON cannot be used as a substitute for those rows, and this increment does not regenerate evaluation episodes or claim retrospective recovery.

The v6.49 script's exact in-memory row fields were inspected. v6.55 adds a strict schema contract, an explicit adapter for those exact fields, and an adapter that runs v6.54 nested grouped-CV separately within each fixed `(depth, reward_model, exploration)` cell when the caller supplies the original raw rows.

## 1. Source-derived row schema

The exact in-memory `result_rows` record emitted by `experiments/uct_realized_return_external_outcome_v649.py` contains:

| Field | Meaning / role |
|---|---|
| `depth` | Benchmark tree depth; condition field |
| `reward_model` | Reward-model stratum; condition field |
| `world_index` | Source-world identity; grouping key |
| `exploration` | Frozen UCT exploration-grid value; condition field |
| `replicate` | Search replicate within a source world; repeated row, not grouping key |
| `mean_realized_return` | Predictive outcome |
| `mean_evaluation_mc_se` | Monte Carlo standard-error diagnostic |
| `tree_nodes_total` | Baseline compute feature |
| `search_wall_seconds` | Baseline elapsed-time feature |
| `mean_visited_state_fraction` | Baseline coverage feature |
| `mean_peer_disagreement` | Incremental predictor |

The adapter maps `world_index` to `source_world_id` and creates a stable composite `row_id` from `(depth, reward_model, exploration, world_index, replicate)`. Replicate remains separate from the source-world grouping key. Each cell is analyzed independently by the adapter; this is an implementation of the historical v6.49 cell-wise layout, **not** a decision that separate-context models are the scientifically preferred primary model.

## 2. Added implementation

- `src/aether_v6/v649_analysis_schema_v655.py`
  - `adapt_v649_run_records(...)` maps exact v6.49 in-memory row fields to the normalized schema. It cannot reconstruct absent rows.
  - `validate_v649_run_records(...)` checks required fields, finite numeric values, ranges, row uniqueness, unique world-replicate pairs, balanced replicate structure, and optional expected world/replicate counts.
  - `run_v649_nested_grouped_cv(...)` invokes v6.54 nested grouped-CV within each fixed cell, grouping exclusively by source-world identity and preserving row/replicate identity.
  - Estimator, hyperparameter grid, scoring function, fold counts, and expected sample structure are explicit caller inputs. No default model family or tuning grid is silently selected.

## 3. RT-03 through RT-06 disposition

| Finding | v6.55 result | Decision |
|---|---|---|
| RT-03: pooled vs separate context models | Source schema identifies depth, reward model, and exploration as fixed cell dimensions. The extant v6.49 analysis ran separate CV per cell. No persisted row table or declared target-population estimand establishes whether context pooling is appropriate. | **OPEN.** Cell-wise adapter is a compatibility path, not a frozen scientific model choice. A pooled/interaction alternative requires a prespecified estimand and development-only comparison using retained raw rows. |
| RT-04: equal-resource comparator | v6.49 compares predictive feature sets (baseline predictors vs baseline plus disagreement), not algorithms under equal compute/resource budgets. Disagreement construction uses eight search replicas; its runtime/operational availability was not included in the predictive feature cost accounting. | **OPEN.** No canonical operational comparator, resource envelope, or measured full cost parity is established. |
| RT-05: leaf-level MC precision | v6.49 records only run-averaged `mean_evaluation_mc_se` in the in-memory row; the aggregate JSON reports summary MC-SE diagnostics. Leaf-level episode outcomes are not retained in the checked-in result. | **OPEN.** Cannot derive leaf-level precision or a fixed per-stratum episode budget from run-level aggregate summaries. |
| RT-06: primary estimand / multiplicity | v6.49 reports an equal-weighted descriptive mean over 12 fixed cells and an exploratory bootstrap interval conditional on fitted CV models. This is not evidence that equal cell weights represent the target population, and no practical-effect threshold or confirmatory multiplicity hierarchy is frozen. | **OPEN.** Do not promote the descriptive macro-average into the primary confirmatory estimand. |

RT-08 remains open for causal/operational intervention claims. Predictive association is not intervention benefit.

## 4. Tests and validation

The v6.55 tests cover exact field adaptation, recognition of the run-level schema, rejection of aggregate summaries as raw data, duplicate world/replicate rejection, unbalanced replicate rejection, non-finite/range rejection, and end-to-end nested grouped-CV execution on a synthetic fixture.

- v6.55 schema/adapter tests: 7 expected (recorded in release test output).
- Combined targeted suite: to be reported in release status.
- Full integrated suite: not run unless separately recorded.
- No real v6.49 row table was found or generated.
- No new evaluation episodes, UCT searches, worlds, seeds, or confirmatory runs.

## 5. Data and inference boundaries

The checked-in v6.49 JSON has 12 condition summaries, but no `result_rows`, no row-level prediction records, and no raw episode-level rewards. The v6.49 source code's local `result_rows` are discarded after summary construction. A future real-data integration must first persist the original run-level records with the schema above and immutable provenance. Do not rerun the 18,874,368 evaluation episodes merely to recreate missing intermediate rows and describe them as historical raw data.

The nested-CV adapter emits OOF predictions and fold audit records only when actual row-level inputs are supplied. Its synthetic test proves software behavior, not AETHER result validity. Bootstrap uncertainty that refits the complete model-selection pipeline remains unimplemented; v6.49's conditional-on-fitted-model bootstrap limitation remains.

## 6. Gate state and restrictions

No gate changes: G0 OPEN; G1 NOT PASSED; G2 OPEN/incomplete; G3 OPEN/not demonstrated; G4 OPEN/NOT PASSED; G5 OPEN/incomplete; G6 NOT FROZEN.

No confirmatory seeds/runs, no exploration coefficient selection/change, and no claims of external independent review. Historical P0–P11, Track A, Track B, and v6.44–v6.54 evidence remain preserved.

## Conclusion

v6.55 closes a schema-definition and adapter-engineering gap, but it also confirms that the actual v6.49 row-level table is not persisted in the integrated workspace. The scientific decisions RT-03–RT-06 cannot responsibly be finalized from aggregate summaries alone. The next prerequisite is recovery of the original raw run-level records (if retained externally) or a separately approved new development data-collection plan—not silent reconstruction from aggregate JSON.
