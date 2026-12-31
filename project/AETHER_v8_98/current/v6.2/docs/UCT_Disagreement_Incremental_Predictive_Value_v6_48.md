# AETHER v6.48 — Does peer disagreement add held-out predictive value?

**Classification:** secondary grouped cross-validation reanalysis of the verified v6.44 development dataset. No new UCT searches, worlds, or seeds were generated.

## Question

Does leave-one-run-out peer policy disagreement improve prediction of oracle action mismatch on unseen worlds beyond simpler search-effort/coverage diagnostics?

## Data provenance

The analysis reopens the v6.44 checkpoint set and calls the v6.47 reconstruction pipeline. All 1,152 checkpoint unit hashes are verified before use. It reconstructs 36,864 candidate records, 36,864 policy maps, and 9,216 run-level records (96 worlds × 8 runs × 12 depth/reward/exploration cells). The v6.47 Bellman identity check is repeated; maximum absolute discrepancy is recorded in the raw result JSON.

## Predeclared comparison within this audit

- Outcome: each run's mean visited-state oracle action-mismatch fraction, averaged over the four candidate leaves.
- Baseline predictors: mean tree-node count, sampling wall-clock time, and visited-state coverage.
- Extended model: baseline predictors plus leave-one-run-out common-visited peer disagreement.
- Model: ordinary least squares with an intercept; predictors standardized using training-fold means and standard deviations; no outcome clipping.
- Validation: deterministic five-fold **grouped-by-world** cross-validation. All eight runs from a world remain together in one fold; no world contributes observations to both training and test folds.
- Uncertainty: paired world-cluster bootstrap (2,000 draws) of the held-out RMSE improvement (baseline RMSE minus extended-model RMSE), separately for each of 12 cells.
- Exploration grid remains frozen at 0.5, sqrt(2), and 2.0.

## Results

Adding disagreement reduced held-out RMSE in all 12 cells. Every cell's exploratory paired world-cluster 95% percentile interval for RMSE improvement was above zero.

| Depth | Reward model | c | Baseline RMSE | + disagreement RMSE | RMSE improvement | 95% cluster interval |
|---:|---|---:|---:|---:|---:|---:|
| 3 | Correlated Gaussian | 0.5 | 0.14699 | 0.09214 | 0.05485 | [0.04790, 0.06177] |
| 3 | Correlated Gaussian | sqrt(2) | 0.13911 | 0.08677 | 0.05235 | [0.04453, 0.05987] |
| 3 | Correlated Gaussian | 2.0 | 0.13510 | 0.07798 | 0.05712 | [0.05143, 0.06296] |
| 3 | Uncorrelated Uniform | 0.5 | 0.17922 | 0.15703 | 0.02219 | [0.01405, 0.03157] |
| 3 | Uncorrelated Uniform | sqrt(2) | 0.16567 | 0.15137 | 0.01430 | [0.00640, 0.02146] |
| 3 | Uncorrelated Uniform | 2.0 | 0.16581 | 0.15211 | 0.01370 | [0.00844, 0.01893] |
| 4 | Correlated Gaussian | 0.5 | 0.09130 | 0.05874 | 0.03256 | [0.02772, 0.03765] |
| 4 | Correlated Gaussian | sqrt(2) | 0.08787 | 0.05513 | 0.03274 | [0.02771, 0.03758] |
| 4 | Correlated Gaussian | 2.0 | 0.08010 | 0.04918 | 0.03091 | [0.02653, 0.03519] |
| 4 | Uncorrelated Uniform | 0.5 | 0.10063 | 0.09315 | 0.00748 | [0.00435, 0.01027] |
| 4 | Uncorrelated Uniform | sqrt(2) | 0.10040 | 0.09253 | 0.00788 | [0.00488, 0.01087] |
| 4 | Uncorrelated Uniform | 2.0 | 0.09902 | 0.09178 | 0.00725 | [0.00505, 0.00952] |

Mean relative RMSE reduction across the six correlated-Gaussian cells was 38.12%; across the six Uniform cells it was 8.65%. These are descriptive averages, not pooled inferential effects.

## Interpretation

Within this benchmark and this particular v6.44 dataset, peer disagreement contains predictive information about oracle action mismatch beyond the three recorded baseline diagnostics. The improvement is larger in the correlated-Gaussian cells and more modest in the Uniform cells.

This is a useful diagnostic signal candidate, **not** evidence that disagreement is causal, that intervening to reduce it improves decisions, or that it generalizes beyond this benchmark. The oracle outcome uses privileged latent arm means. Disagreement and mismatch are both derived from policy maps, so shared policy-map structure remains a possible explanation. Grouped cross-validation prevents world leakage but does not create an independent replication: all folds reuse the same 96 worlds per stratum.

## Explicit limitations

1. No independent fresh-seed replication was run; this is a secondary reanalysis of v6.44.
2. The oracle labels are privileged and unavailable to a deployed agent.
3. Internal action-value gaps were not consistently logged and are excluded, not imputed.
4. The predictive model is linear OLS only; nonlinear alternatives were not explored or selected.
5. Twelve cell-wise intervals are exploratory and not multiplicity-adjusted.
6. Peer disagreement requires multiple search runs in the same world; its practical online availability/cost is not established.
7. Predictive value does not imply causal or intervention value.

## Reproducibility

Run from `current/v6.2`:

```bash
PYTHONPATH=src python experiments/uct_disagreement_predictive_value_v648.py
```

Raw result: `results/dev/uct_disagreement_predictive_value_v6_48.json`.

Targeted test: `tests/test_uct_disagreement_predictive_value_v648.py`.

## Gate status

No research gate is promoted. G0 external review remains outstanding; G1 remains NOT PASSED; G2/G3/G5 remain OPEN; G4 remains OPEN / NOT PASSED; G6 is not frozen. No confirmatory seed manifest is generated. The next valid step is an independently reviewed, preregistered fresh-seed study with a deployment-available outcome and a predeclared predictive comparison.
