# AETHER v6.38 — UCT policy observability and joint regret/disagreement audit

**Classification:** development replay / diagnostic analysis; not confirmatory evidence.

## Objective

v6.37 computed policy disagreement transiently but did not preserve the complete state-to-action maps. v6.38 replays the exact v6.37 deterministic world and search seed functions, serializes every extracted policy map, and estimates the association between world-level policy disagreement and world-level policy regret.

## Design

- 48 independent latent worlds per condition; 8 independent search streams per world and exploration coefficient.
- Depths 3 and 4; correlated Gaussian and uncorrelated Uniform reward models.
- Frozen exploration grid: 0.5, sqrt(2), 2.0; LEFT fallback retained.
- Four candidate state-actions per world; 18,432 candidate records and 18,432 serialized policy maps.
- Exact same seed functions as v6.37: this is a reproducibility replay, **not** an independent replication.
- Per world/coefficient, disagreement is averaged across all replicate pairs and four candidate leaves, comparing actions only on states represented in both maps.
- For each condition/coefficient, Pearson correlation and linear slope relate 48 world-level mean regrets to within-world pairwise policy disagreement.
- 5,000 nonparametric bootstrap draws resample independent worlds; percentile 95% intervals. No multiplicity adjustment.

## Main results

Pearson correlation between world mean regret and within-world policy disagreement (95% world-bootstrap interval):

| Depth | Reward model | c | r | 95% interval |
|---:|---|---:|---:|---:|
| 3 | Correlated Gaussian | 0.5 | 0.450 | [0.302, 0.615] |
| 3 | Correlated Gaussian | sqrt(2) | 0.316 | [0.059, 0.502] |
| 3 | Correlated Gaussian | 2.0 | 0.198 | [-0.044, 0.425] |
| 3 | Uncorrelated Uniform | 0.5 | -0.019 | [-0.298, 0.243] |
| 3 | Uncorrelated Uniform | sqrt(2) | 0.068 | [-0.208, 0.337] |
| 3 | Uncorrelated Uniform | 2.0 | 0.145 | [-0.161, 0.426] |
| 4 | Correlated Gaussian | 0.5 | 0.145 | [-0.206, 0.427] |
| 4 | Correlated Gaussian | sqrt(2) | 0.126 | [-0.076, 0.340] |
| 4 | Correlated Gaussian | 2.0 | 0.219 | [-0.023, 0.441] |
| 4 | Uncorrelated Uniform | 0.5 | 0.195 | [-0.037, 0.421] |
| 4 | Uncorrelated Uniform | sqrt(2) | 0.402 | [0.162, 0.622] |
| 4 | Uncorrelated Uniform | 2.0 | 0.053 | [-0.183, 0.284] |

## Interpretation

- Positive associations appear in several cells, but the pattern is heterogeneous across depth, reward model, and exploration coefficient.
- The strongest estimated association is depth-4 Uniform at c=sqrt(2) (r=0.402; interval [0.162, 0.622]); this is exploratory and one of multiple unadjusted comparisons.
- Depth-3 correlated Gaussian shows positive association at c=0.5 and sqrt(2), but not clearly at c=2.0. Depth-4 correlated Gaussian intervals all include zero.
- Therefore, the data do **not** support a universal claim that policy disagreement explains regret. Association is not causation; both may be driven by latent-world difficulty or other factors.
- State coverage is handled by intersecting represented states, so the metric is conditional on common represented states. The serialized maps expose this limitation and enable future coverage-aware analyses.
- The v6.37 seed design is replayed, not independently replicated. Bootstrap intervals are descriptive, unadjusted, and based on 48 worlds per cell.

## Validation

Targeted tests validate output cardinality, complete map serialization, action vocabulary, world-level aggregation, and correlation interval structure. Python compilation passed. The full integrated test suite remains NOT VERIFIED.

## Reproduction

From `current/v6.2`:

```bash
PYTHONPATH=src python -m experiments.uct_policy_observability_audit_v638
PYTHONPATH=src pytest -q tests/test_uct_policy_observability_v638.py
```

Output: `results/dev/uct_policy_observability_audit_v6_38.json`.

## Gate status

No exploration coefficient is selected or changed. No confirmatory seed manifest is generated. G4 remains OPEN / NOT PASSED; Gaussian rollout likelihood calibration remains unresolved. This experiment does not establish canonical UCT fidelity or AETHER superiority.
