# AETHER v6.37 — larger nested UCT precision audit

**Classification:** development-only replication. This is not preregistered confirmatory evidence, not a canonical UCT benchmark result, and does not close any research gate. The exploration grid is frozen at `{0.5, sqrt(2), 2.0}`; no tuning or parameter selection was performed.

## Design

- 48 independent latent worlds per depth/reward-model condition (up from 24 in v6.35).
- 8 independent UCT search streams per world/coefficient/candidate (up from 4).
- Depths 3 and 4; correlated Gaussian and uncorrelated Uniform reward models.
- All four height-1 candidate state-actions.
- Per-candidate rollout budget remains `4 * number_of_terminal_arms` (32 at depth 3; 64 at depth 4).
- Separate deterministic seed ranges for latent worlds and search streams.
- Same LEFT fallback as v6.35; same frozen coefficient grid.
- 18,432 candidate-level rows; 4,608 world/replicate aggregates.

## Precision rationale

The largest v6.35 estimated SD of world-level mean regret was about 0.04448. Under a normal approximation, 48 worlds imply a 95% half-width near 0.0126. We therefore targeted approximately 0.013 precision in the worst observed cell. This is a planning heuristic, not a formal power guarantee; the actual v6.37 half-widths are reported in the raw JSON. The observed depth-4 correlated-Gaussian c=0.5 half-width was about 0.01335, slightly above the heuristic target.

## Mean regret and uncertainty

Means with 95% world-cluster bootstrap percentile intervals (5,000 draws; 48 worlds resampled; search replicates averaged within world):

| Depth | Model | c=0.5 | c=sqrt(2) | c=2.0 |
|---:|---|---:|---:|---:|
| 3 | Correlated Gaussian | 0.05462 [0.04550, 0.06531] | 0.03170 [0.02657, 0.03793] | **0.02966 [0.02531, 0.03412]** |
| 3 | Uncorrelated Uniform | **0.00591 [0.00538, 0.00647]** | 0.00611 [0.00558, 0.00665] | 0.00595 [0.00534, 0.00658] |
| 4 | Correlated Gaussian | 0.10982 [0.09701, 0.12294] | 0.07121 [0.06215, 0.08195] | **0.05870 [0.05252, 0.06525]** |
| 4 | Uncorrelated Uniform | **0.00975 [0.00919, 0.01033]** | 0.01009 [0.00952, 0.01071] | 0.01010 [0.00944, 0.01073] |

Paired-world contrasts (first coefficient minus second) indicate c=0.5 has higher regret than c=2.0 in both correlated-Gaussian cells; c=sqrt(2) vs c=2.0 is not clearly separated at depth 3 but is separated in depth 4 in this exploratory bootstrap. Uniform contrasts all include zero. Intervals are unadjusted across multiple comparisons; do not interpret them as confirmatory tests or select a coefficient from them.

## Policy disagreement

Mean pairwise state-action disagreement across independent search streams:

| Depth | Model | c=0.5 | c=sqrt(2) | c=2.0 |
|---:|---|---:|---:|---:|
| 3 | Correlated Gaussian | 31.7% | 26.5% | 24.4% |
| 3 | Uncorrelated Uniform | 47.0% | 48.4% | 47.0% |
| 4 | Correlated Gaussian | 33.7% | 28.9% | 26.8% |
| 4 | Uncorrelated Uniform | 47.3% | 46.9% | 47.9% |

In the correlated-Gaussian cells, higher tested exploration coefficients coincide with lower policy disagreement and lower regret. In Uniform cells neither metric shows a stable ordering. This is descriptive; causal interpretation is not warranted. Policy maps were not serialized in v6.37, so world-level regret/disagreement correlation was not estimated. That omission is recorded rather than imputed.

## Cost and implementation observations

Mean tree simulations per candidate matched the planned 32/64 budgets in the reported summaries. Wall time is recorded but is machine- and load-dependent; it is not a hardware-normalized comparison. Tree-node counts and fallback fractions are in candidate-level raw records. No claim of equal primitive computation across algorithms is made.

## Limitations and gate status

- The 48-world/8-stream experiment is larger but remains development evidence, not preregistered confirmation.
- Bootstrap intervals are unadjusted for multiple comparisons.
- Normal-approximation precision planning uses v6.35 variance estimates; actual intervals must govern interpretation.
- Exact latent-world policy regret is an offline diagnostic unavailable to an online method.
- Policy maps were not persisted, preventing world-level joint regret/disagreement analysis.
- This does not establish posterior likelihood calibration, canonical UCT fidelity, or AETHER superiority.
- G4 remains OPEN / NOT PASSED; G0 independent review outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G6 not frozen. No confirmatory seeds generated.
- Full integrated suite status is determined by the validation record; targeted tests and compileall are not a substitute.

## Reproduction

```bash
PYTHONPATH=src python experiments/uct_nested_precision_audit_v637.py
PYTHONPATH=src python experiments/uct_nested_precision_inference_v637.py
PYTHONPATH=src pytest -q tests/test_uct_nested_precision_v637.py
```

Raw outputs: `results/dev/uct_nested_precision_audit_v6_37.json` and `results/dev/uct_nested_precision_inference_v6_37.json`.
