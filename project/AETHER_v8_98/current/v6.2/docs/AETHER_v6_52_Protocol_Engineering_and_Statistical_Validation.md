# AETHER v6.52 — Protocol Engineering and Statistical Validation

**Date:** 3 December 2026  
**Classification:** development infrastructure and protocol-validation increment. No new worlds, UCT searches, evaluation episodes, confirmatory seeds, or gate promotions.

## 1. Decision

v6.52 converts selected implementable v6.51 safeguards into tested reusable primitives. It does not resolve the independent-review requirement and does not freeze the candidate study protocol.

## 2. Implemented safeguards

| v6.51 finding | v6.52 implementation | Evidence | Remaining limitation |
|---|---|---|---|
| RT-01 bootstrap source-world leakage | `deterministic_group_folds`, `group_fold_labels`, `source_world_cluster_bootstrap`, `validate_group_fold_partition` | Unit tests verify deterministic grouped folds, duplicate-source grouping, and cluster resampling | Not yet wired into the full confirmatory experiment pipeline |
| RT-02 paired evaluation uncertainty | `paired_episode_bootstrap` | Unit tests verify identical episode-ID resampling across policies and reject mismatched supports | v6.49 raw episode rewards do not exist; this helper applies only to future persisted episode-level outcomes |
| RT-04 compute-cost omission | `validate_compute_cost_record` | Unit tests enforce CPU, wall, coordination, memory, concurrency, deadline fields and units | Does not select the equal-resource comparator or establish cost parity |
| RT-07 deterministic grouped folds | Deterministic seeded fold assignment and row-level labels | Repeated source-world IDs receive one fold label | OLS pipeline, missing-data policy, numerical solver and any nested model selection still require final protocol freeze |

## 3. API contract

Module: `src/aether_v6/study_protocol_v652.py`

- `deterministic_group_folds(source_world_ids, n_splits, seed)` returns a partition of unique source-world IDs.
- `group_fold_labels(...)` returns one label per row; repeated source-world IDs share a label.
- `source_world_cluster_bootstrap(...)` samples source-world clusters and returns draw IDs plus original row indices. Repeated draws preserve source-world identity.
- `paired_episode_bootstrap(rewards_by_policy, seed)` requires identical non-empty episode-ID support and applies one sampled episode sequence to every policy.
- `validate_compute_cost_record(record)` validates explicit compute-cost fields and units.

These are primitives, not a complete nested bootstrap/CV engine. The experiment pipeline must retain source-world IDs separately from bootstrap draw IDs and must persist episode rewards keyed by policy/context/world/episode before using paired resampling.

## 4. Tests and validation

Targeted command:

```bash
PYTHONPATH="current/v6.2:current/v6.2/src" pytest -q   current/v6.2/tests/test_study_protocol_v652.py   current/v6.2/tests/test_uct_policy_evaluation_v649.py   current/v6.2/tests/test_uct_disagreement_predictive_value_v648.py   current/v6.2/tests/test_uct_metric_inference_review_v646.py   current/v6.2/tests/test_uct_oracle_action_quality_v647.py
```

Targeted result: **24 passed**. The first attempt omitted the package root from `PYTHONPATH` and failed test collection for an existing `experiments` import; rerunning with both package root and `src` on `PYTHONPATH` passed. This setup correction is recorded rather than hidden.

The full integrated suite was attempted twice but did not complete before the execution time limit (both attempts stopped during collection/execution at approximately 41% progress). It is therefore NOT VERIFIED; no total pass count is claimed. No performance benchmark or production-scale bootstrap run was performed.

## 5. Protocol decisions deliberately left open

- RT-03: separate context-specific models versus pooled model with context effects.
- RT-04: equal-resource comparator, operational objective, and scheduling regime.
- RT-05: fixed episode count per context/condition based on a disjoint development pilot.
- RT-06: confirmatory hierarchy, practical-effect threshold, and multiplicity family.
- RT-07: complete deterministic preprocessing, missing-data, solver, and nested-selection rules.
- RT-08: a randomized intervention study would be required for any causal/operational improvement claim.

These decisions require independent review and cannot be settled by internal implementation convenience.

## 6. Scientific status

All v6.44–v6.49 results remain development/hypothesis-generating. v6.49 reuses v6.44 worlds and frozen policies; its realized-return predictive lift is not an independent-world replication. No new experimental evidence was created in v6.52.

G0 OPEN; G1 NOT PASSED; G2 OPEN/incomplete; G3 OPEN/not demonstrated; G4 OPEN/NOT PASSED; G5 OPEN/incomplete; G6 NOT FROZEN. Confirmatory seeds remain prohibited.

## 7. Next action

Obtain qualified independent human review of the v6.51 packet and v6.52 executable safeguards. Resolve blocking comments, integrate the approved design into a tested experiment pipeline, and only then consider a disjoint development pilot. Do not generate confirmatory seeds until all applicable gates and freeze requirements are met.


## 8. Workspace integrity and historical preservation

- v6.51 package-manifest files checked against the working package: 1502.
- Existing package files unchanged by SHA-256: 1501.
- Existing package files with changed hashes (expected to include governance/status/master-plan updates and test-cache metadata): 1.
- Missing prior package files: 0.
- Historical files checked against v6.51 workspace manifest: 1746.
- Historical files changed: 0.
- Historical files missing: 0.
- New v6.52 package manifest entries: 1635.
- New v6.52 workspace manifest entries: 3547.

Changed package paths are recorded in `docs/review/v6_52_manifest_delta.json`; no historical directory content was intentionally edited.


## 8. Workspace integrity and historical preservation

- v6.51 package-manifest files checked against the working package: 1502.
- Existing package files unchanged by SHA-256: 1501.
- Existing package files with changed hashes (expected to include governance/status/master-plan updates and test-cache metadata): 1.
- Missing prior package files: 0.
- Historical files checked against v6.51 workspace manifest: 1746.
- Historical files changed: 0.
- Historical files missing: 0.
- New v6.52 package manifest entries: 1635.
- New v6.52 workspace manifest entries: 3547.

Changed package paths are recorded in `docs/review/v6_52_manifest_delta.json`; no historical directory content was intentionally edited.
