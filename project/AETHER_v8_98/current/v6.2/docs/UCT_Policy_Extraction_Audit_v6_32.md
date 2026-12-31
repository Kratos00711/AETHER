# AETHER v6.32 — UCT policy extraction and exploration audit

**Classification:** development diagnostic; not preregistered or confirmatory. **Gate effect:** none; G4 remains OPEN / NOT PASSED.

## Question

Does the high extracted-policy regret observed in v6.31 depend on the deterministic LEFT fallback for unvisited states, and how sensitive is the extracted policy to UCT's exploration coefficient?

## Design

- Depths 3 and 4; correlated-Gaussian and uncorrelated-Uniform reward models.
- Six independently sampled latent environments per depth/model condition.
- All four height-1 PST frontier state-actions per environment.
- One budget of `4 × number of terminal arms` UCT simulations per candidate.
- Exploration coefficients 0.5, sqrt(2), and 2.0.
- Explicit unvisited-state fallbacks: LEFT, RIGHT, and seeded random.
- For each extracted policy, compute exact policy value by dynamic programming in that environment; report regret against exact optimal Q*.
- Record visited/fallback states, tree nodes, simulations and search wall time.

There are 24 candidate-world rows per condition (6 environments × 4 candidate state-actions), not 24 independent environments. The three fallback variants share the same underlying UCT tree, isolating extraction fallback rather than search randomness.

## Findings

At depth 4, correlated Gaussian:

| Exploration | Mean policy regret | Mean fallback fraction |
|---:|---:|---:|
| 0.5 | 0.13909 | 0.00000 |
| sqrt(2) | 0.08515 | 0.02778 |
| 2.0 | 0.07237 | 0.00000 |

At depth 4, uncorrelated Uniform:

| Exploration | Mean policy regret | Mean fallback fraction |
|---:|---:|---:|
| 0.5 | 0.00718 | 0.00694 |
| sqrt(2) | 0.00829 | 0.00000 |
| 2.0 | 0.00917 | 0.00000 |

Depth 3 correlated-Gaussian regret was 0.02164, 0.01342, and 0.01478 for the same exploration values. Depth 3 uncorrelated-Uniform regret was 0.00558, 0.00211, and 0.00589.

Fallback choice had no material effect in the reported aggregate comparisons because nearly all reachable states were visited; where fallback states existed, their fraction was small. This means the v6.31 LEFT fallback is not the main explanation for the large depth-4 correlated-Gaussian policy regret in this audit. Exploration coefficient/search allocation is more consequential in this small diagnostic. No coefficient is selected as globally best: the best value differs by depth and reward model, and this grid was not evaluated on a separate tuning/holdout split.

Average measured search wall time was approximately 0.30–0.36 ms per candidate at depth 3 and 0.78–0.83 ms at depth 4 on this run. These values are machine-load dependent, include Python implementation overhead, and are not a cross-method runtime comparison.

## Interpretation and limitations

1. UCT policy extraction is not simply failing because of a LEFT fallback: fallback fractions were essentially zero in most conditions and fallback variants shared the same tree.
2. Exploration coefficient materially changes extracted-policy regret, particularly for depth-4 correlated Gaussian environments.
3. This remains a small development diagnostic (six latent environments per condition), not evidence of a universal best exploration coefficient or a canonical baseline reproduction.
4. Exact evaluation uses the latent environment to score a policy; it is an audit oracle, not information available to the algorithm during search.
5. Wall-clock measurements are descriptive only. No matched end-to-end runtime comparison has been conducted.
6. Rollout mean bias and Gaussian likelihood/posterior calibration remain separate unresolved questions.

## Validation

- v6.32 extraction tests: 3 passed.
- Compile check: passed.
- Full integrated test suite: not verified.

## Next

Use a disjoint tuning split to select exploration and extraction settings, then evaluate once on held-out latent environments. Add larger independent environment counts and compare UCT's internal action-value policy with alternative search controls under matched primitive operation and wall-clock budgets. Keep G4 OPEN / NOT PASSED until canonical baseline fidelity and rollout-likelihood calibration are independently established.
