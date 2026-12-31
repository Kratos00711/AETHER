# AETHER v6.41 — Within-world run-level regret/disagreement audit

**Classification:** deterministic reanalysis of v6.40 records. This is not a new UCT replication, not confirmatory evidence, and not a causal analysis.

## Question

Does an individual UCT search run that is more different from its peers in the *same latent world* also have higher exact policy regret, after removing between-world mean differences?

This addresses a limitation of v6.38–v6.40 world-level analyses: worlds that are intrinsically difficult can have both higher average regret and higher average disagreement, creating an ecological association even if the run-level relationship is weak.

## Data and estimand

- Source: `results/dev/uct_policy_visitation_instrumentation_v6_40.json`.
- 48 independent worlds per condition, 8 search replicates per world, 4 candidate leaves per run.
- Depths 3/4; correlated Gaussian and uncorrelated Uniform reward models.
- Frozen exploration grid: 0.5, sqrt(2), 2.0.
- 4,608 run-level records across 12 conditions.
- Run regret: mean exact policy regret over the four candidate leaves.
- Run-to-peer disagreement: for each candidate leaf, compare a run's extracted policy with each of the other seven runs, calculate action mismatch only over states visited by both runs, average across the seven peers, then average across the four candidate leaves.
- World fixed effects: subtract each world's mean run regret and mean run-to-peer disagreement before computing the pooled association. This controls additive between-world level differences.
- Uncertainty: 5,000 nonparametric bootstrap draws resampling worlds as clusters and retaining all eight run records within each sampled world.

The disagreement score measures how atypical a run's policy is relative to its seven peers. It is not a direct measure of temporal instability within a single run.

## Results

Fixed-effect Pearson correlations and 95% world-cluster bootstrap intervals:

| Depth | Reward model | c | Pearson r | 95% interval | Fixed-effect Spearman |
|---:|---|---:|---:|---:|---:|
| 3 | Correlated Gaussian | 0.5 | 0.732 | [0.659, 0.798] | 0.723 |
| 3 | Correlated Gaussian | sqrt(2) | 0.753 | [0.708, 0.803] | 0.766 |
| 3 | Correlated Gaussian | 2.0 | 0.706 | [0.653, 0.758] | 0.814 |
| 3 | Uniform | 0.5 | 0.488 | [0.406, 0.566] | 0.465 |
| 3 | Uniform | sqrt(2) | 0.486 | [0.387, 0.577] | 0.315 |
| 3 | Uniform | 2.0 | 0.498 | [0.406, 0.586] | 0.433 |
| 4 | Correlated Gaussian | 0.5 | 0.552 | [0.475, 0.623] | 0.561 |
| 4 | Correlated Gaussian | sqrt(2) | 0.557 | [0.482, 0.645] | 0.595 |
| 4 | Correlated Gaussian | 2.0 | 0.693 | [0.631, 0.755] | 0.642 |
| 4 | Uniform | 0.5 | 0.365 | [0.267, 0.460] | 0.306 |
| 4 | Uniform | sqrt(2) | 0.440 | [0.341, 0.532] | 0.350 |
| 4 | Uniform | 2.0 | 0.443 | [0.367, 0.515] | 0.358 |

All 12 cluster-bootstrap intervals are positive in this replay. Mean within-world Kendall tau-b ranges from approximately 0.247 to 0.723. The fraction of worlds with positive within-world Pearson correlation ranges from 0.833 to 1.000.

## Interpretation

The run-level association remains positive after removing each world's mean. Therefore, the v6.38–v6.40 association is not explained solely by additive between-world difficulty differences in this benchmark. Runs that are more different from their peers tend also to have higher exact policy regret.

This is a materially stronger diagnostic association than the earlier world-level association. It still does **not** show that disagreement causes regret, that disagreement is a sufficient diagnostic, or that deliberately reducing disagreement will improve decisions. Both metrics are derived from the same extracted policy maps, and the eight run-level observations within a world are dependent because each run's disagreement score uses the other seven runs. The cluster bootstrap retains that within-world dependence.

Other limitations:
- Deterministic reanalysis of the same v6.40 seed design; not independent replication.
- Only eight search runs per world; within-world correlation estimates are noisy.
- Twelve conditions are reported without multiplicity adjustment; intervals are exploratory.
- The fixed-effect estimand removes additive world means; it does not adjust for every possible run-level confounder or nonlinear world-by-run interaction.
- The disagreement score is leave-one-run-out peer disagreement, not within-run policy trajectory instability.
- No coefficient is selected or retuned.

## Reproduction

```bash
PYTHONPATH=src python experiments/uct_within_world_runlevel_audit_v641.py
PYTHONPATH=src pytest -q tests/test_uct_within_world_runlevel_v641.py
```

Raw results: `results/dev/uct_within_world_runlevel_audit_v6_41.json`.

## Gate status

No gate is promoted. G0 independent mathematical review remains outstanding; G1 is NOT PASSED; G2/G3/G5 remain OPEN; G4 remains OPEN / NOT PASSED. Gaussian rollout likelihood calibration is unresolved. Full integrated suite remains NOT VERIFIED. No confirmatory seed manifest has been generated.

## Next

Before causal language or method modification, run a preregistered independent development replication with more worlds and search replicates, preserving full per-run policies and visit masks. Add predeclared run-level covariates (tree simulations, node expansions, coverage, runtime) and test whether disagreement adds predictive information beyond computational effort. Keep the current exploration grid frozen until a separate tuning design is justified.
