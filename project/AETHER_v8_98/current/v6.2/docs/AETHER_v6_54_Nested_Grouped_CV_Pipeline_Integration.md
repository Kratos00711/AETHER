# AETHER v6.54 — Nested Grouped-CV Pipeline Integration

**Date:** 3 December 2026  
**Base:** Complete v6.53 integrated workspace  
**Classification:** Development infrastructure and synthetic-fixture validation only. Not a confirmatory experiment, preregistration, or gate pass.

## Executive summary

v6.54 implements a reusable end-to-end nested grouped cross-validation runner for the current predictive-analysis workstream. It uses source-world IDs as the grouping unit in both outer evaluation and inner hyperparameter selection. It emits out-of-fold predictions, per-fold model-selection results, an inspectable fold audit, and a deterministic row-level fold manifest.

The pipeline is designed to reduce leakage risks; it does not decide the scientific estimand, context pooling strategy, primary outcome, practical-effect threshold, or equal-resource comparator. It has been tested only on synthetic fixtures and relevant historical regression tests. It has not been run on AETHER's held-out or confirmatory data.

## 1. Implementation

Module: `src/aether_v6/nested_grouped_cv_v654.py`

Public API:
- `run_nested_grouped_cv(...)`
- `validate_provenance(...)`

### Outer evaluation
- Source-world IDs are partitioned into deterministic outer folds.
- Every row belonging to one source world is assigned to the same outer fold.
- Each row receives exactly one out-of-fold prediction.
- The selected model is refitted on all outer-training rows and evaluated once on the held-out outer fold.

### Inner model selection
- Inner folds are formed only from the outer-training source worlds.
- Each candidate parameter configuration is evaluated on the same inner grouped folds.
- Candidate selection uses only the mean inner-fold score.
- The outer test fold is not passed to candidate selection or model fitting.
- The selected candidate is refitted on the complete outer-training partition.

### Preprocessing isolation
All learned preprocessing (imputation, scaling, feature selection, dimensionality reduction, etc.) must be placed inside the supplied scikit-learn estimator, normally a `Pipeline`. The runner clones and fits that estimator independently for each inner training partition and outer refit.

The runner cannot detect preprocessing performed by a caller before passing `X`. Therefore the API contract and tests require preprocessing to be encapsulated in the estimator. This remains an integration responsibility when connecting the runner to the real AETHER analysis.

### Provenance and bootstrap copies
- `source_world_ids` are the grouping key.
- `bootstrap_draw_ids` are separate provenance identifiers and are never used as fold groups.
- Repeated copies of a source world remain in one fold, preventing a source world from appearing in both train and validation partitions.
- Row identity is unique as `(bootstrap_draw_id, row_id)` when bootstrap draw IDs are supplied.
- A row-level manifest records typed representations of row, draw, source-world, and outer-fold identifiers.

### Audit output
The result contains:
- out-of-fold predictions and fold labels;
- per-outer-fold selected parameters and inner candidate scores;
- outer-fold scores and sample counts;
- inner and outer-refit source-world train/validation sets;
- deterministic row-level fold manifest.

The identifier fields in the manifest use type names and `repr` for audit readability. They are not a general-purpose lossless serialization format for arbitrary Python objects; retain the original source data and ID columns alongside the manifest.

## 2. Tests and validation

New test module: `tests/test_nested_grouped_cv_v654.py`

The six synthetic-fixture tests cover:
1. Complete out-of-fold coverage and disjoint source-world groups in every inner/outer audit record.
2. Learned preprocessing fit only on training partitions, using a recording transformer inside a pipeline.
3. Bootstrap copies retaining source-world grouping while draw IDs remain distinct provenance.
4. Duplicate row IDs rejected unless distinct draw IDs disambiguate repeated bootstrap copies.
5. Insufficient unique source-world counts rejected.
6. Deterministic fold manifest, model selection and predictions for fixed data/configuration/seed.

Validation executed:
- New v6.54 test module: **6 passed**.
- Combined targeted suite (v6.52 protocol tests, v6.54 nested grouped-CV tests, and relevant v6.46–v6.49 regression tests): **34 passed**.
- Python compilation: passed.
- Full integrated suite: NOT RUN / NOT VERIFIED.
- No performance or scale benchmark was run.

## 3. Limitations and unresolved protocol choices

This is a generic grouped-CV engine, not yet the final AETHER predictive-analysis pipeline.

Still unresolved:
- RT-03: separate context-specific models versus pooled models with context effects.
- RT-04: concrete equal-resource comparator, operational objective and resource envelope.
- RT-05: leaf-level Monte Carlo precision and fixed per-stratum episode budget.
- RT-06: primary macro estimand, context weights, practical-effect threshold and multiplicity family.
- RT-08: predictive association does not identify intervention benefit; a separate randomized matched-budget intervention is needed for causal/operational claims.

Further engineering required before real analysis integration:
- freeze feature schema and missing-data rules;
- bind the exact preprocessing/model pipeline and scoring function;
- decide whether context is stratified, pooled, or handled by a predeclared interaction model;
- define outer/inner split counts and minimum independent source-world counts per stratum;
- persist the fold manifest and complete model/configuration hashes;
- add end-to-end tests against the actual AETHER analysis input schema;
- define how any bootstrap uncertainty procedure wraps the entire model-selection process without splitting source-world clusters.

## 4. Scientific status

No new worlds, UCT searches, evaluation episodes, or confirmatory seeds/runs were generated. No v6.44–v6.49 numerical results were reanalysed or changed. This increment provides software test evidence only, not new evidence for AETHER's scientific hypotheses.

Gate state unchanged:
- G0 OPEN — no qualified independent human review.
- G1 NOT PASSED.
- G2 OPEN / incomplete.
- G3 OPEN / not demonstrated.
- G4 OPEN / NOT PASSED.
- G5 OPEN / incomplete.
- G6 NOT FROZEN.

**Conclusion:** RT-01/RT-07 are further mitigated by a tested nested grouped-CV utility, but remain open for integration into the actual analysis pipeline and protocol freeze. v6.54 does not authorize confirmatory seeds or runs.
