# AETHER v6.35 — nested UCT policy variance decomposition

**Classification:** development diagnostic; not preregistered or confirmatory. No hyperparameter retuning was performed.

## Question

How much of the variation in extracted UCT policy regret is associated with (a) different latent environments and (b) independent search streams within the same fixed environment? Do independent search streams produce materially different continuation policies?

## Design

- 24 independently sampled latent worlds per depth/reward-model condition.
- 4 independent UCT search streams per world, coefficient, and candidate state-action.
- Depths 3 and 4; correlated Gaussian and uncorrelated Uniform reward models.
- Exploration grid retained unchanged: 0.5, sqrt(2), 2.0. These are comparisons, not newly selected values.
- Four height-1 PST candidate state-actions per world.
- Per-candidate rollout sample budget: 4 times the number of terminal arms (32 at depth 3; 64 at depth 4).
- Fixed LEFT fallback; exact latent-world policy regret evaluated offline.
- 4,608 candidate-level records, 1,152 world/replicate aggregate records.
- Separate deterministic seed ranges for latent worlds and search streams.

## Findings

Mean policy regret (four candidate actions averaged within world and replicate):

| Depth | Reward model | c=0.5 | c=sqrt(2) | c=2.0 |
|---:|---|---:|---:|---:|
| 3 | Correlated Gaussian | 0.04638 | 0.03212 | **0.02848** |
| 3 | Uncorrelated Uniform | 0.00560 | 0.00589 | **0.00535** |
| 4 | Correlated Gaussian | 0.09752 | 0.06161 | **0.05187** |
| 4 | Uncorrelated Uniform | 0.01019 | **0.00965** | 0.01064 |

These are descriptive means, not confirmatory rankings. No coefficient was selected from these outcomes.

Pairwise extracted-policy disagreement across independent search streams, averaged over common represented states:

| Depth | Reward model | c=0.5 | c=sqrt(2) | c=2.0 |
|---:|---|---:|---:|---:|
| 3 | Correlated Gaussian | 0.299 | 0.273 | 0.255 |
| 3 | Uncorrelated Uniform | 0.481 | 0.491 | 0.481 |
| 4 | Correlated Gaussian | 0.338 | 0.301 | 0.274 |
| 4 | Uncorrelated Uniform | 0.495 | 0.474 | 0.476 |

Independent search streams often extract different actions, even when the latent world is held fixed. Disagreement is especially high in the uncorrelated Uniform condition. It is a policy-instability diagnostic, not itself a regret or calibration metric.

The balanced nested method-of-moments estimate of the between-world variance component was zero after truncation in several conditions. This means the observed between-world variance of replicate means did not exceed the estimated within-world contribution divided by four in those cells; it does **not** prove that true environment heterogeneity is zero. With only four replicates per world, component estimates are noisy. Report raw components and do not over-interpret the clipped descriptive fraction.

All conditions had the expected actual UCT simulation counts (32/64 per candidate in this implementation). Wall time was around 0.0003–0.0005 s per candidate at depth 3 and 0.00077–0.00079 s at depth 4 on this run; these values are machine-load dependent and not a cross-method cost claim.

## Interpretation

1. Search-stream randomness and policy extraction instability are material in this benchmark.
2. In correlated Gaussian settings, larger tested exploration coefficients had lower mean regret in this development sample; this does not justify choosing c=2.0 for future confirmatory work.
3. In uncorrelated Uniform settings, the ranking is mixed and the gaps are small relative to the need for stronger uncertainty quantification.
4. The experiment does not establish a universal decomposition of algorithmic error, nor does it isolate all transition, observation, rollout-policy, and adaptive-search contributions.

## Limitations and safeguards

- 24 worlds × 4 search streams remains development-scale.
- Four candidate regrets are aggregated within each world/replicate; they are not treated as independent worlds.
- The nested variance components are descriptive method-of-moments estimates and can be unstable/negative before truncation.
- Exact latent-world policy regret is an offline diagnostic unavailable to an online algorithm.
- Same benchmark family and same model assumptions; no external benchmark validation.
- No tuning on v6.35 outcomes; do not replace frozen v6.33/v6.34 settings.
- Full integrated suite not claimed unless explicitly run to completion.

## Reproducibility

Run from this package directory:

```bash
PYTHONPATH=src python experiments/uct_variance_decomposition_v635.py
```

Raw output: `results/dev/uct_variance_decomposition_v6_35.json`.
