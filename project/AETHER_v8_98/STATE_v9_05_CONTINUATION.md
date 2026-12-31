# Continuation state — v9.05

Resume from this workspace. Preserve `current/v6.2` as the active branch and keep P0–P11/Track A frozen.

## v9.05 additions
- `current/v6.2/src/aether_v6/bbrl_experiment_matrix_v905.py`
- `current/v6.2/tests/test_bbrl_experiment_matrix_v905.py`
- `external_evidence/BBRL/experiment_matrix_v905/V9_05_GC_PAIRED_CONDITION_PLAN.json`
- `external_evidence/BBRL/experiment_matrix_v905/V9_05_GC_RUN_LEDGER_INITIAL.json`
- `external_evidence/BBRL/experiment_matrix_v905/V9_05_ARTIFACT_BINDINGS.json`
- `external_evidence/BBRL/experiment_matrix_v905/V9_05_ARTIFACT_BINDING_AUDIT.json`

## GC plan
Four conditions: BEB accurate/inaccurate and BFS3 accurate/inaccurate. Pair members share offline/run seeds, parameters, environment and test-experiment hash. Prior artifact hashes are distinct. The exact input/prior bindings rehashed successfully for all four conditions. Initial run ledger remains PLANNED; do not report results from it.

## Validation
27 new tests passed; focused regression 461 passed, 910 deselected; compile check passed.

## Next
v9.06: audit native computation counters, separate wall/CPU/resource accounting, determine defensible budget units, and explicitly approve/reject compute-normalized BEB/BFS3 comparison. Do not invent a shared work counter if the native implementation does not expose one.

## Scientific blockers
S3 notation ambiguity; F6 timeout; GAP-06 safe-simulation discrepancy; shared native BEB/BFS3 computation counter absent. Full confirmatory and independent reproduction pending.
