# AETHER v6.34 — independent-seed replication of frozen UCT exploration settings

**Classification:** development replication only; not preregistered or confirmatory.

## Question

Do exploration coefficients selected exclusively on v6.33 tuning environments retain their performance on a new, disjoint environment seed range?

## Frozen choices

The v6.33 choices were copied unchanged:

| Depth | Reward model | Frozen exploration coefficient |
|---:|---|---:|
| 3 | Correlated Gaussian | sqrt(2) |
| 3 | Uncorrelated Uniform | 0.5 |
| 4 | Correlated Gaussian | 2.0 |
| 4 | Uncorrelated Uniform | 0.5 |

No v6.34 outcome was used to change these choices. The full three-value grid (0.5, sqrt(2), 2.0) is reported for context, but the fresh-split grid minimum is post-hoc descriptive and is not substituted for the frozen setting.

## Design

- 24 independent latent environments per depth/reward-model condition.
- Depths 3 and 4; correlated Gaussian and uncorrelated Uniform reward models.
- Four height-1 PST candidate state-actions per environment.
- 4 × number-of-terminal-arms rollout samples per candidate.
- Fixed LEFT fallback, matching v6.33.
- New world seed range beginning above 73 million; separate deterministic UCT RNG streams.
- Exact latent-world policy regret is used only as an offline simulator diagnostic.
- Cost ledger records rollout samples, actual UCT tree simulations, terminal-first-transition bypasses, tree nodes, fallback fraction and wall-clock time.

## Results

Mean policy regret averaged over candidate actions within each world, then over 24 independent worlds:

| Depth / reward model | Exploration | Frozen v6.33 choice? | Mean regret |
|---|---:|:---:|---:|
| 3 / Correlated Gaussian | 0.5 | No | 0.05352 |
| 3 / Correlated Gaussian | sqrt(2) | Yes | 0.03492 |
| 3 / Correlated Gaussian | 2.0 | No | **0.02748** |
| 3 / Uncorrelated Uniform | 0.5 | Yes | 0.00648 |
| 3 / Uncorrelated Uniform | sqrt(2) | No | **0.00494** |
| 3 / Uncorrelated Uniform | 2.0 | No | 0.00716 |
| 4 / Correlated Gaussian | 0.5 | No | 0.11585 |
| 4 / Correlated Gaussian | sqrt(2) | No | **0.06823** |
| 4 / Correlated Gaussian | 2.0 | Yes | 0.07480 |
| 4 / Uncorrelated Uniform | 0.5 | Yes | 0.00927 |
| 4 / Uncorrelated Uniform | sqrt(2) | No | 0.00930 |
| 4 / Uncorrelated Uniform | 2.0 | No | **0.00877** |

The frozen v6.33 setting was not the lowest fresh-split grid mean in any of the four conditions. This is a warning about tuning instability / weak transfer for this small benchmark and three-point grid. It is not a formal hypothesis test, proof of universal non-transfer, or permission to select the fresh-split winner retrospectively.

## Cost observations and caveats

At the chosen budget, each candidate executed 32 tree simulations at depth 3 and 64 at depth 4; no terminal-first-transition bypasses occurred in this particular run. Mean tree-node counts were approximately 5.96–5.99 (depth 3) and 13.74–13.97 (depth 4). Mean wall time ranged roughly 0.00029–0.00087 seconds per candidate at depth 3 and 0.00081–0.00089 seconds at depth 4. These timings are machine-load dependent and too small for strong wall-clock comparisons. Node count is a structural proxy, not byte-accurate memory. This is not a canonical matched-primitive-cost comparison across algorithms.

The 95% normal intervals in the raw JSON are descriptive only. The experiment uses 24 worlds per condition, a small benchmark family and an offline oracle score. It does not establish generalization beyond these environments.

## Interpretation and next step

The v6.33 hyperparameter choice did not reproduce as the best member of the tested grid on the new environment seeds. Preserve the frozen choice and report the replication as-is. Next, investigate whether tuning instability is driven by environment heterogeneity, low budget, or policy-regret noise using a predeclared larger development design and variance decomposition. Do not retune on this split and do not promote G4.

**Gate status:** G4 remains OPEN / NOT PASSED. Adaptive rollout mean and Gaussian likelihood calibration remain unresolved. Full integrated suite remains NOT VERIFIED. No confirmatory seeds generated.
