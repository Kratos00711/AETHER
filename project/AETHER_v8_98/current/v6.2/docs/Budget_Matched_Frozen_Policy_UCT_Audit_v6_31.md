# AETHER v6.31 — budget-matched frozen-policy / UCT audit

**Date:** 2026-12-02  
**Classification:** development diagnostic; not preregistered or confirmatory.

## Question

Does the v6.30 same-world frozen-policy advantage persist when each candidate state-action receives the same count of noisy terminal-arm observations for policy training/search?

## Design

- Depths 3 and 4; correlated Gaussian and uncorrelated Uniform latent reward models.
- Eight independent latent environments per depth/model condition.
- All eight height-1 PST state-actions evaluated per environment.
- Per-candidate budgets: `B = 2N` and `B = 4N`, where `N=2^depth` arms.
- Frozen-policy controls: (i) balanced-random arm allocation, (ii) a policy-disagreement allocation heuristic. Both receive exactly B noisy arm observations, freeze the DP-derived state-to-action map, and are evaluated on 512 disjoint-stream, noise-free rollouts.
- Persistent UCT receives exactly B simulations per candidate with exploration coefficient 0.5. The resulting visited action-value means are converted into a frozen state-to-action map; unvisited states default deterministically to LEFT. That extracted map is evaluated on 512 disjoint-stream, noise-free rollouts.
- Policy regret is computed exactly from the latent environment as `Q* - V(policy)` for the candidate first action. Rollout-mean bias is the held-out empirical policy value minus `Q*`.

## Results

Mean policy regret / mean absolute rollout-mean bias:

| Depth | Model | B | Balanced random | Policy disagreement | UCT extracted policy |
|---:|---|---:|---:|---:|---:|
| 3 | Correlated Gaussian | 16 | 0.01205 / 0.02169 | 0.00690 / 0.01853 | 0.08851 / 0.09478 |
| 3 | Correlated Gaussian | 32 | 0.00034 / 0.01642 | 0.00111 / 0.00957 | 0.04094 / 0.04641 |
| 3 | Uncorrelated Uniform | 16 | 0.00693 / 0.00718 | 0.00327 / 0.00372 | 0.00391 / 0.00425 |
| 3 | Uncorrelated Uniform | 32 | 0.00298 / 0.00340 | 0.00247 / 0.00296 | 0.00830 / 0.00857 |
| 4 | Correlated Gaussian | 32 | 0.01993 / 0.03330 | 0.01467 / 0.03192 | 0.12939 / 0.13928 |
| 4 | Correlated Gaussian | 64 | 0.00890 / 0.02209 | 0.00585 / 0.01839 | 0.06557 / 0.08464 |
| 4 | Uncorrelated Uniform | 32 | 0.00975 / 0.01000 | 0.00995 / 0.00978 | 0.01168 / 0.01183 |
| 4 | Uncorrelated Uniform | 64 | 0.00752 / 0.00759 | 0.00878 / 0.00870 | 0.01171 / 0.01157 |

Each cell summarizes 64 candidate-world rows (8 worlds × 8 candidate state-actions). Raw row-level records are retained in `results/dev/budget_matched_policy_uct_v6_31.json`.

## Interpretation

1. Under these selected finite budgets, the policy-disagreement heuristic often improves on balanced-random allocation for correlated Gaussian conditions, but not uniformly across all conditions. It is a new heuristic, not an established optimal allocation method.
2. The UCT-extracted frozen map has notably higher policy regret in correlated Gaussian conditions. This is consistent with finite-budget UCT failing to explore/estimate enough of the continuation policy under this setup.
3. These results do **not** show frozen policies are generally superior to UCT. UCT and direct arm sampling have equal counts of terminal reward observations per candidate, but not equal wall-clock/computational cost: UCT additionally incurs tree selection, expansion, transition simulation and backup. The extracted UCT policy also uses a deterministic LEFT fallback for unvisited states, which may contribute to regret.
4. A candidate-specific frozen policy is trained separately for each candidate, intentionally avoiding amortizing one trained policy over all candidates. This makes the per-candidate observation budget explicit but is not necessarily the most efficient deployment architecture.
5. Eight worlds per condition and 512 evaluation rollouts are development-scale. No formal superiority test, power claim, or confirmatory inference is made.
6. Rollout-mean bias is reported separately from exact policy regret because finite held-out Monte Carlo evaluation adds sampling error.

## Decision

- Preserve v6.29 and v6.30 unchanged.
- Keep G4 OPEN / NOT PASSED. This audit does not establish canonical UCT fidelity, Gaussian likelihood calibration, or matched wall-clock fairness.
- Do not alter Gaussian likelihood variance based on these means.
- Before scaling: improve UCT policy extraction (explicit visitation/fallback reporting), include a compute-cost ledger, run broader independent worlds, and compare exploration coefficients with a predeclared tuning split.

## Reproducibility

Runner: `experiments/budget_matched_policy_uct_v631.py`  
Implementation: `src/aether_v6/budgeted_frozen_policy.py`  
Tests: `tests/test_budgeted_frozen_policy_v631.py`  
Raw results: `results/dev/budget_matched_policy_uct_v6_31.json`
