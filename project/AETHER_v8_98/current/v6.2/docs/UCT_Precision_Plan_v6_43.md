# AETHER v6.43 — UCT disagreement-association precision plan

## Question

How many independent latent worlds are needed to estimate the within-world run-level association between policy disagreement and exact policy regret with a useful precision target, while preserving the v6.41 disagreement estimand?

## Verified pilot data

Source: `results/dev/uct_within_world_runlevel_audit_v6_41.json`.

- 48 independent worlds per depth × reward-model × exploration cell.
- Eight UCT runs per world; each run's leave-one-out disagreement score is defined relative to the other seven runs.
- 12 cells: two depths, two reward models, three frozen exploration coefficients.
- Existing source is a deterministic reanalysis of v6.40 data, not an independent replication.

The v6.42 ZIP was found to be stale and lacks v6.39–v6.42 artifacts. Its conversationally reported numerical results are excluded. See `Release_Continuity_and_v6_42_Integrity_Audit_v6_43.md`.

## Method

`experiments/uct_precision_plan_v643.py` resamples independent world clusters with replacement. For every selected cluster, all eight run-level observations are retained. This preserves within-world dependence among leave-one-out disagreement scores. It evaluates target cluster counts 48, 64, 80, 96, 120 and 160, using 3,000 bootstrap draws for each of the 12 cells and each target count.

The predeclared design criterion for this planning exercise is a projected percentile-bootstrap 95% interval half-width ≤0.07 for the within-world Pearson correlation in **every** cell. This threshold is a design precision choice, not a scientific effect threshold.

## Projection

| Worlds per depth/reward stratum | Maximum projected half-width across 12 cells |
|---:|---:|
| 48 | 0.0984 |
| 64 | 0.0841 |
| 80 | 0.0748 |
| 96 | **0.0681** |
| 120 | 0.0624 |
| 160 | 0.0547 |

Thus, 96 is the smallest tested target meeting the planning criterion.

## Proposed independent development replication

- Four depth × reward-model strata.
- 96 unique latent worlds per stratum (384 total).
- Pair the same latent worlds across the three frozen exploration coefficients.
- Eight independent UCT search streams per world/coefficient.
- 9,216 UCT runs and 36,864 candidate-level records.
- Preserve the per-state policy maps, visited masks, visit counts, node expansions, simulation counts, runtime and memory counters.
- Keep exploration coefficients fixed at 0.5, sqrt(2), and 2.0; no tuning on evaluation worlds.

## Limitations and decision rule

This is pilot-based cluster-resampling precision projection, **not** a formal power calculation or guarantee. It assumes the 48 observed v6.41 clusters represent the future development-world distribution. It may be optimistic under tail behaviour or new heterogeneity. The plan keeps eight runs per world because changing the number of peers changes the disagreement estimand. If a new independent pilot reveals materially different cluster variation, revise the design before the full run and document the change.

The proposed design is a development replication only. Do not call it confirmatory and do not generate the confirmatory seed manifest until G0–G5 are resolved and the complete protocol is frozen.
