# AETHER v6.36 — hierarchical bootstrap audit of UCT policy instability

**Classification:** development-only uncertainty analysis of the existing v6.35 dataset. This is not a new experiment, not preregistered, and not confirmatory. No exploration coefficient was selected or changed.

## Purpose and method

v6.35 contained 24 latent worlds per condition and four independent search streams per world/coefficient. v6.36 reanalyses those records with a two-stage cluster bootstrap: sample 24 worlds with replacement, then sample four search replicates with replacement within each selected world. The statistic gives each world equal weight. Four candidate state-action regrets were already averaged within each world/replicate, avoiding candidate-level pseudoreplication.

- 2,000 bootstrap draws; deterministic RNG seed 636035.
- 95% percentile intervals for mean policy regret.
- Paired-world coefficient contrasts (first coefficient minus second); positive values mean the first has higher regret.
- Descriptive correlation between each world's mean regret and its within-world replicate SD, with bootstrap intervals.
- Source data: `results/dev/uct_variance_decomposition_v6_35.json`.

## Mean regret and hierarchical bootstrap intervals

| Depth | Model | c=0.5 | c=sqrt(2) | c=2.0 |
|---:|---|---:|---:|---:|
| 3 | Correlated Gaussian | 0.04638 [0.03284, 0.06168] | 0.03212 [0.02293, 0.04221] | 0.02848 [0.02070, 0.03786] |
| 3 | Uncorrelated Uniform | 0.00560 [0.00449, 0.00680] | 0.00589 [0.00473, 0.00717] | 0.00535 [0.00430, 0.00655] |
| 4 | Correlated Gaussian | 0.09752 [0.07943, 0.12112] | 0.06161 [0.04943, 0.07540] | 0.05187 [0.03832, 0.06919] |
| 4 | Uncorrelated Uniform | 0.01019 [0.00901, 0.01150] | 0.00965 [0.00864, 0.01078] | 0.01064 [0.00942, 0.01200] |

Brackets are 95% hierarchical-bootstrap percentile intervals. They quantify resampling uncertainty conditional on the small v6.35 dataset; they do not replace additional independent worlds or search runs.

## Paired coefficient contrasts

| Depth / model | Contrast | Mean difference | 95% interval |
|---|---|---:|---:|
| 3 / Correlated Gaussian | 0.5 − sqrt(2) | 0.01427 | [-0.00005, 0.02952] |
| 3 / Correlated Gaussian | 0.5 − 2.0 | 0.01790 | [0.00216, 0.03398] |
| 3 / Correlated Gaussian | sqrt(2) − 2.0 | 0.00364 | [-0.00879, 0.01512] |
| 3 / Uniform | 0.5 − sqrt(2) | -0.00029 | [-0.00140, 0.00080] |
| 3 / Uniform | 0.5 − 2.0 | 0.00025 | [-0.00092, 0.00144] |
| 3 / Uniform | sqrt(2) − 2.0 | 0.00054 | [-0.00093, 0.00183] |
| 4 / Correlated Gaussian | 0.5 − sqrt(2) | 0.03591 | [0.01732, 0.05803] |
| 4 / Correlated Gaussian | 0.5 − 2.0 | 0.04565 | [0.02786, 0.06537] |
| 4 / Correlated Gaussian | sqrt(2) − 2.0 | 0.00974 | [-0.00880, 0.02780] |
| 4 / Uniform | 0.5 − sqrt(2) | 0.00055 | [-0.00050, 0.00163] |
| 4 / Uniform | 0.5 − 2.0 | -0.00045 | [-0.00183, 0.00097] |
| 4 / Uniform | sqrt(2) − 2.0 | -0.00099 | [-0.00227, 0.00030] |

The most consistent separation is between c=0.5 and larger coefficients in the correlated-Gaussian cells, especially depth 4. Most contrasts in the uncorrelated-Uniform cells overlap zero. These are exploratory intervals across multiple comparisons; no multiplicity-adjusted confirmatory claims are made.

## Regret instability association

Across the four conditions, the correlation between world-average regret and within-world replicate SD was positive (approximately 0.25–0.83), but uncertainty was wide. This is descriptive association only; it does not show that run-to-run instability causes regret. It also does not replace the separate policy-action disagreement metric from v6.35.

## Limitations

- Only 24 worlds and four search replicates per world are available. Bootstrap intervals can be unstable with few clusters.
- The analysis reuses v6.35 data; no new independent evidence is created.
- Percentile intervals are not multiplicity-adjusted.
- The association between mean regret and replicate SD is not causal.
- Exact latent-world policy regret is an offline diagnostic unavailable to an online method.
- No coefficient is selected; v6.33/v6.34 frozen settings remain historical and unchanged.

## Reproduction

```bash
PYTHONPATH=src:. python experiments/uct_hierarchical_bootstrap_v636.py
PYTHONPATH=src:. pytest -q tests/test_uct_hierarchical_bootstrap_v636.py tests/test_uct_variance_decomposition_v635.py
```

Raw output: `results/dev/uct_hierarchical_bootstrap_v6_36.json`.
