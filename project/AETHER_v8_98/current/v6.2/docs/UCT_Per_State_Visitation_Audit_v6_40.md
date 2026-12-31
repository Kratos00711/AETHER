# AETHER v6.40 — Per-state UCT visitation instrumentation audit

**Classification:** development replay of the v6.37 deterministic seed design; not an independent replication or confirmatory experiment.

## Objective

v6.39 could not distinguish policy disagreement on states visited by both UCT runs from disagreement involving fallback actions, because v6.38 had saved only fallback-inclusive maps and aggregate visit counts. v6.40 adds exact per-state visit masks and node visit counts at extraction time, then decomposes pairwise disagreement.

## Design

- Same deterministic world and search seed functions as v6.37/v6.38; this is a reproducibility replay, not new independent evidence.
- 48 worlds per condition; 8 independent UCT runs per world; 4 candidate state-actions; depths 3 and 4.
- Correlated Gaussian and uncorrelated Uniform reward models.
- Frozen exploration grid: 0.5, sqrt(2), 2.0; fixed LEFT fallback.
- 18,432 candidate records and 18,432 policy maps.
- 5,000 world-cluster bootstrap draws for Pearson correlations between regret and common-visited-state disagreement.
- Independent statistical unit remains the latent world (n=48 per cell); candidate leaves and UCT runs are nested observations.

## Instrumentation added

`extract_uct_policy` now returns:
- `visited_state_keys`: exact states with at least one backed-up action visit.
- `state_visit_counts`: per-state node visit counts.
- Existing aggregate `visited_states`, `fallback_states`, and `represented_states` are retained.

Every candidate record and policy-map record serializes the visited keys and counts separately from the fallback-inclusive policy map. This prevents a fallback action from being mistaken for an observed UCT decision.

## Coverage findings

| Depth | Reward model | c | Mean actual visited-state fraction | Mean fallback fraction |
|---:|---|---:|---:|---:|
| 3 | correlated_gaussian | 0.5 | 100.00% | 0.00% |
| 3 | correlated_gaussian | 1.41 | 100.00% | 0.00% |
| 3 | correlated_gaussian | 2 | 100.00% | 0.00% |
| 3 | uncorrelated_uniform | 0.5 | 100.00% | 0.00% |
| 3 | uncorrelated_uniform | 1.41 | 100.00% | 0.00% |
| 3 | uncorrelated_uniform | 2 | 100.00% | 0.00% |
| 4 | correlated_gaussian | 0.5 | 99.66% | 0.34% |
| 4 | correlated_gaussian | 1.41 | 99.77% | 0.23% |
| 4 | correlated_gaussian | 2 | 99.85% | 0.15% |
| 4 | uncorrelated_uniform | 0.5 | 99.92% | 0.08% |
| 4 | uncorrelated_uniform | 1.41 | 99.99% | 0.01% |
| 4 | uncorrelated_uniform | 2 | 99.98% | 0.02% |

Depth 3 reached all reachable decision states in every candidate run. Depth 4 mean actual coverage was approximately 99.66%–99.99%, with some individual candidate runs reaching only 5 of 6 states (83.33%). The fallback action is fixed LEFT, so fallback-only disagreement between two jointly unvisited states is zero whenever such states are compared; in this run, the fallback-only action-disagreement correlation is undefined because it is constant.

## Disagreement decomposition

For each pair of independent search runs and each candidate leaf, we separately calculate:
1. **Common-visited disagreement:** action mismatch rate restricted to states visited by both runs.
2. **Full-map disagreement:** mismatch rate across the represented state universe, including fallback entries.
3. **One-sided visitation:** number of states visited by exactly one run.
4. **Both-fallback states:** states unvisited by both runs, with action mismatch reported separately.

World summaries average over the four candidate leaves before the cross-world association is calculated. Positive correlations are exploratory associations, not causal effects.

## Regret association results

| Depth | Reward model | c | r: regret vs common-visited disagreement | 95% world-bootstrap interval | r: regret vs full-map disagreement | Mean one-sided states / pair-leaf |
|---:|---|---:|---:|---:|---:|---:|
| 3 | correlated_gaussian | 0.5 | 0.450 | [0.302, 0.615] | 0.450 | 0.0000 |
| 3 | correlated_gaussian | 1.41 | 0.316 | [0.059, 0.502] | 0.316 | 0.0000 |
| 3 | correlated_gaussian | 2 | 0.198 | [-0.044, 0.425] | 0.198 | 0.0000 |
| 3 | uncorrelated_uniform | 0.5 | -0.019 | [-0.298, 0.243] | -0.019 | 0.0000 |
| 3 | uncorrelated_uniform | 1.41 | 0.068 | [-0.208, 0.337] | 0.068 | 0.0000 |
| 3 | uncorrelated_uniform | 2 | 0.145 | [-0.161, 0.426] | 0.145 | 0.0000 |
| 4 | correlated_gaussian | 0.5 | 0.132 | [-0.216, 0.415] | 0.145 | 0.0404 |
| 4 | correlated_gaussian | 1.41 | 0.103 | [-0.089, 0.333] | 0.126 | 0.0273 |
| 4 | correlated_gaussian | 2 | 0.226 | [-0.015, 0.449] | 0.219 | 0.0175 |
| 4 | uncorrelated_uniform | 0.5 | 0.196 | [-0.036, 0.420] | 0.195 | 0.0091 |
| 4 | uncorrelated_uniform | 1.41 | 0.405 | [0.162, 0.626] | 0.402 | 0.0013 |
| 4 | uncorrelated_uniform | 2 | 0.050 | [-0.185, 0.283] | 0.053 | 0.0026 |

### Interpretation

- Depth-3 results are unchanged by the common-visited restriction because all reachable states were visited.
- At depth 4, common-visited disagreement and full-map disagreement are close; the small one-sided-visit burden does not explain most observed disagreement in this benchmark.
- The strongest positive common-visited association remains depth-3 correlated Gaussian at c=0.5 (r≈0.450; interval excludes zero), and depth-4 uncorrelated Uniform at c=sqrt(2) (r≈0.405; interval excludes zero).
- Most other intervals include zero. No universal disagreement-regret relationship is established.
- Because fallback is fixed LEFT, jointly unvisited states do not generate fallback-only action disagreement. The analysis cannot infer the effect of alternative fallback policies.
- Correlation remains non-causal; world difficulty, reward geometry, and search dynamics may affect both regret and policy instability.
- Intervals are exploratory and unadjusted for the 12 condition/coefficient comparisons.

## Validation

- 10 targeted tests passed (new visitation instrumentation plus v6.38/v6.39 UCT regression tests).
- Python compilation passed for source, tests, and experiment modules.
- Experiment completed: 18,432 candidate records; 18,432 policy maps; 12 association cells.
- Full integrated suite: **NOT VERIFIED**.

## Reproduction

```bash
PYTHONPATH=src python -m experiments.uct_policy_visitation_instrumentation_v640
PYTHONPATH=src pytest -q tests/test_uct_policy_visitation_v640.py tests/test_uct_coverage_robust_association_v639.py tests/test_uct_policy_observability_v638.py
```

Output: `results/dev/uct_policy_visitation_instrumentation_v6_40.json`.

## Gate status

No parameter selection or retuning. No confirmatory seed manifest. G0 independent mathematical review remains outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen. Gaussian rollout likelihood calibration remains unresolved. This audit does not establish canonical UCT fidelity or AETHER superiority.

## Next

v6.41 should investigate whether within-world disagreement predicts *within-world replicate regret* after controlling for world-level mean difficulty, and whether this relationship persists across new independent worlds. Keep the exploration grid frozen; do not convert this exploratory correlation into a causal claim.
