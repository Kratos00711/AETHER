# AETHER v6.39 — Coverage-aware and robust policy/regret association audit

**Classification:** development reanalysis of v6.38's deterministic replay; not an independent replication and not confirmatory evidence.

## Objective

v6.38 preserved full policy maps and reported Pearson associations between world-level regret and within-world policy disagreement. v6.39 reanalyses those maps with rank-based statistics and explicitly separates fallback-inclusive policy-map representation from actual UCT state visitation.

## Data and design

- Reuses the 18,432 policy maps and 18,432 candidate records from `uct_policy_observability_audit_v6_38.json`.
- 48 independent worlds per condition; 8 UCT search replicates per world and exploration coefficient; 4 candidate state-actions.
- Depths 3 and 4; correlated Gaussian and uncorrelated Uniform reward models.
- Frozen exploration grid: 0.5, sqrt(2), 2.0.
- All four candidate leaves are averaged within each world before statistical analysis. The independent unit is the world (n=48), not candidate leaves or search runs.
- 5,000 percentile-bootstrap draws resample worlds. Pearson and Spearman intervals are reported; Kendall tau-b is a robust rank statistic reported as a point estimate. Intervals are descriptive and unadjusted for the 12 comparisons.
- This is a deterministic replay of v6.38/v6.37 seeds, not new independent evidence.

## Critical coverage distinction

The serialized policy maps include explicit fallback actions. Therefore **map representation coverage is 100% in all 12 condition/coefficient cells**, and pairwise map Jaccard/common-state coverage is 100%. This does not mean every state was visited by UCT.

The candidate diagnostics show actual state-visit coverage:
- Depth 3: 100% in all cells.
- Depth 4: mean coverage ranges from 99.6636% to 99.9891%.
- Some individual depth-4 candidate runs visited only 5 of 6 states (minimum coverage 83.3%); the remainder was supplied by fallback.

**Important data limitation:** v6.38 stored fallback-inclusive action maps but not a per-state visited mask. Consequently, v6.39 cannot validly compute policy disagreement restricted to states visited by both runs. It reports full-map disagreement (including fallback actions) separately from aggregate actual search coverage/fallback fraction. A future instrumentation patch must serialize `visited_state_keys` or a per-state visited flag before making visited-only disagreement claims.

## Regret versus policy disagreement

Each cell reports Pearson and Spearman correlations with 95% world-bootstrap intervals, plus Kendall tau-b. Positive values indicate that higher disagreement tends to accompany higher regret.

| Depth | Reward model | c | Pearson r [95% interval] | Spearman rho [95% interval] | Kendall tau-b |
|---:|---|---:|---:|---:|---:|
| 3 | correlated_gaussian | 0.5 | 0.450 [0.300, 0.614] | 0.471 [0.202, 0.676] | 0.324 |
| 3 | correlated_gaussian | 1.41 | 0.316 [0.052, 0.504] | 0.293 [0.014, 0.527] | 0.215 |
| 3 | correlated_gaussian | 2 | 0.198 [-0.050, 0.428] | 0.174 [-0.087, 0.423] | 0.142 |
| 3 | uncorrelated_uniform | 0.5 | -0.019 [-0.294, 0.235] | -0.080 [-0.361, 0.207] | -0.064 |
| 3 | uncorrelated_uniform | 1.41 | 0.068 [-0.210, 0.345] | 0.127 [-0.177, 0.432] | 0.099 |
| 3 | uncorrelated_uniform | 2 | 0.145 [-0.161, 0.415] | 0.025 [-0.281, 0.316] | 0.023 |
| 4 | correlated_gaussian | 0.5 | 0.145 [-0.204, 0.431] | 0.082 [-0.249, 0.379] | 0.055 |
| 4 | correlated_gaussian | 1.41 | 0.126 [-0.080, 0.342] | 0.195 [-0.079, 0.446] | 0.134 |
| 4 | correlated_gaussian | 2 | 0.219 [-0.010, 0.436] | 0.240 [-0.050, 0.500] | 0.169 |
| 4 | uncorrelated_uniform | 0.5 | 0.195 [-0.045, 0.417] | 0.176 [-0.088, 0.442] | 0.126 |
| 4 | uncorrelated_uniform | 1.41 | 0.402 [0.163, 0.630] | 0.409 [0.145, 0.637] | 0.289 |
| 4 | uncorrelated_uniform | 2 | 0.053 [-0.184, 0.280] | 0.045 [-0.209, 0.287] | 0.040 |

## Interpretation

- The strongest robust association is depth-3 correlated Gaussian at c=0.5 (Pearson r=0.450; Spearman rho=0.471), with positive intervals for both measures.
- Depth-3 correlated Gaussian at c=sqrt(2) also shows positive Pearson/Spearman associations, though estimates are smaller.
- Depth-4 uncorrelated Uniform at c=sqrt(2) shows a positive association (Pearson r=0.402; Spearman rho=0.409).
- Most other intervals include zero. The pattern is heterogeneous; no universal disagreement-regret relationship is supported.
- Rank-based analysis broadly agrees with Pearson in the strongest cells, but some cells differ materially. This is another reason not to summarize all conditions with one correlation.
- Actual visit coverage is nearly complete in this experiment, and the small residual fallback rates do not establish that coverage explains regret. Correlations with aggregate coverage/fallback are exploratory and especially fragile because coverage varies very little.
- These are associations only. Latent-world difficulty, reward geometry, and search dynamics may influence both regret and disagreement. No causal interpretation is justified.

## Validation

- 19 targeted tests passed (v6.39 observability tests plus v6.38 and UCT regression tests).
- Python compilation passed.
- 12 association cells, 12 coverage cells, 18 state-depth cells.
- 5,000 world-bootstrap draws per Pearson/Spearman association.
- Full integrated test suite remains **NOT VERIFIED**.

## Reproduction

From `current/v6.2`:

```bash
PYTHONPATH=src python -m experiments.uct_coverage_robust_association_audit_v639
PYTHONPATH=src pytest -q tests/test_uct_coverage_robust_association_v639.py tests/test_uct_policy_observability_v638.py
```

Output: `results/dev/uct_coverage_robust_association_audit_v6_39.json`.

## Gate status

No exploration coefficient is selected or changed. No confirmatory seed manifest is generated. G4 remains OPEN / NOT PASSED; Gaussian rollout likelihood calibration remains unresolved. This reanalysis does not establish canonical UCT fidelity or AETHER superiority.

## Next instrumentation requirement

For v6.40, add exact per-state visit masks to every UCT candidate record and policy map, and retain per-state visit counts. Then compare:
1. disagreement on common visited states;
2. disagreement on states visited by only one run;
3. fallback-only action disagreement;
4. full-map disagreement;
5. regret conditional on coverage and fallback burden.

This will remove the key observability limitation without retuning the exploration grid.
