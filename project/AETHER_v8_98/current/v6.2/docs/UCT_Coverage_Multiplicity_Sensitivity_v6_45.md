# AETHER v6.45 — Coverage sensitivity and multiplicity-aware inference

**Classification:** secondary development-data reanalysis of verified v6.44 data. Not an independent replication and not confirmatory.

## Source integrity and design

- Source: `results/dev/uct_effort_adjusted_replication_v6_44.json`.
- Verified 9,216 run-level records: 96 worlds × 8 replicates × 3 frozen exploration coefficients × 4 depth/reward strata.
- All 12 depth × reward-model × exploration cells reconstructed with exactly 96 worlds and 8 runs per world.
- No new UCT runs, seeds, parameter tuning, or changes to historical results.
- Primary model remains v6.44 within-world standardized regression: disagreement + tree-node count + sampling wall-clock time.

## Coverage sensitivity

Added mean visited-state fraction as a within-world covariate. Where it had no within-world variation, it was explicitly omitted rather than treated as an estimable adjustment. Coverage varied in at least one world in 7/12 cells; in several cells it was at/near ceiling and the term was dropped.

| Depth | Reward model | c | Primary β | Coverage-adjusted β | Δβ | Coverage term |
|---:|---|---:|---:|---:|---:|---|
| 3 | correlated_gaussian | 0.5 | 0.032108 | 0.032108 | +0.000000 | omitted (no within-world variation) |
| 3 | correlated_gaussian | 1.41 | 0.026138 | 0.026138 | +0.000000 | omitted (no within-world variation) |
| 3 | correlated_gaussian | 2 | 0.024730 | 0.024730 | +0.000000 | omitted (no within-world variation) |
| 3 | uncorrelated_uniform | 0.5 | 0.001469 | 0.001472 | +0.000003 | included |
| 3 | uncorrelated_uniform | 1.41 | 0.001654 | 0.001654 | +0.000000 | omitted (no within-world variation) |
| 3 | uncorrelated_uniform | 2 | 0.001506 | 0.001506 | +0.000000 | omitted (no within-world variation) |
| 4 | correlated_gaussian | 0.5 | 0.036547 | 0.036819 | +0.000271 | included |
| 4 | correlated_gaussian | 1.41 | 0.025027 | 0.025052 | +0.000025 | included |
| 4 | correlated_gaussian | 2 | 0.023483 | 0.023480 | -0.000003 | included |
| 4 | uncorrelated_uniform | 0.5 | 0.001622 | 0.001621 | -0.000002 | included |
| 4 | uncorrelated_uniform | 1.41 | 0.001410 | 0.001411 | +0.000001 | included |
| 4 | uncorrelated_uniform | 2 | 0.001693 | 0.001677 | -0.000016 | included |

Across cells where coverage was estimable, adding it changed the disagreement coefficient only slightly. The largest absolute shift was approximately 0.000271 (depth-4 correlated Gaussian, c=0.5). In cells where the coverage term was omitted, the coverage-adjusted estimate equals the primary model by construction. This is not evidence that coverage is irrelevant: near-ceiling coverage provides little within-world identifying variation.

## Other model sensitivity

The disagreement coefficient was also recomputed without wall-clock time and in a coverage-only adjustment. Coefficients remained close to the primary estimates across all 12 cells. Wall-clock time is noisy and hardware-dependent; these analyses are robustness checks, not proof that all computational confounding has been removed.

## Multiplicity-aware inference

The 12 primary disagreement coefficients form one inferential family. We used a paired-world cluster bootstrap with 2,000 draws. Within each depth × reward-model stratum, a single resampled set of 96 world indices was shared across all three exploration coefficients, preserving the paired-world design. The studentized maximum absolute deviation across all 12 coefficients produced a 95% family-wise max-|t| critical value of **2.8746**.

| Depth | Reward model | c | β | Simultaneous 95% max-|t| interval |
|---:|---|---:|---:|---|
| 3 | correlated_gaussian | 0.5 | 0.032108 | [0.025444, 0.038771] |
| 3 | correlated_gaussian | 1.41 | 0.026138 | [0.021466, 0.030811] |
| 3 | correlated_gaussian | 2 | 0.024730 | [0.020279, 0.029181] |
| 3 | uncorrelated_uniform | 0.5 | 0.001469 | [0.001062, 0.001876] |
| 3 | uncorrelated_uniform | 1.41 | 0.001654 | [0.001185, 0.002122] |
| 3 | uncorrelated_uniform | 2 | 0.001506 | [0.001112, 0.001899] |
| 4 | correlated_gaussian | 0.5 | 0.036547 | [0.031200, 0.041895] |
| 4 | correlated_gaussian | 1.41 | 0.025027 | [0.021506, 0.028548] |
| 4 | correlated_gaussian | 2 | 0.023483 | [0.019997, 0.026969] |
| 4 | uncorrelated_uniform | 0.5 | 0.001622 | [0.001199, 0.002046] |
| 4 | uncorrelated_uniform | 1.41 | 0.001410 | [0.001050, 0.001770] |
| 4 | uncorrelated_uniform | 2 | 0.001693 | [0.001311, 0.002074] |

All 12 simultaneous intervals exclude zero. The single-step maxT adjusted p-values are all at the Monte-Carlo resolution floor: **≤ 1/2001 ≈ 0.00050** (2,000 bootstrap draws). This should be reported as a bound, not as an exact p-value of zero or an exact 0.00050. The maxT procedure controls family-wise error for this 12-coefficient family under the specified paired cluster bootstrap; it does not address model misspecification, omitted variables, or causal identification.

## Interpretation and limitations

1. The v6.44 within-world disagreement/regret association is robust to the tested coverage and wall-time sensitivity specifications.
2. Family-wise multiplicity adjustment across the 12 primary coefficients leaves all simultaneous intervals above zero.
3. This is a reanalysis of the same v6.44 data—not new independent evidence.
4. The relationship remains observational; disagreement and regret are derived from the same run policy maps. No causal claim follows.
5. Coverage is near ceiling in many conditions, limiting the ability to estimate its independent contribution.
6. These results do not establish Gaussian posterior calibration, algorithm superiority, or gate passage.

## Reproduction

```bash
cd current/v6.2
python experiments/uct_coverage_multiplicity_sensitivity_v645.py
PYTHONPATH=src pytest -q tests/test_uct_coverage_multiplicity_sensitivity_v645.py
```

Raw machine-readable output: `results/dev/uct_coverage_multiplicity_sensitivity_v6_45.json`.
