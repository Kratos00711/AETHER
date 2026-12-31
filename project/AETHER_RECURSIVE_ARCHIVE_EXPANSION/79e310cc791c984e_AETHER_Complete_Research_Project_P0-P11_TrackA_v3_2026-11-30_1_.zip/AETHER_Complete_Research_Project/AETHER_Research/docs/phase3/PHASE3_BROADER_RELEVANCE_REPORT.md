# P3 broader prediction-relevance development report

**Project:** AETHER  
**Framework:** TRIAGE — Think, Probe, or Act  
**Evidence class:** development-only; frozen test seeds untouched

## Purpose and scope

This experiment extends the original initial-state oracle-vs-uniform diagnostic to a curated state grid and paired full-trajectory comparisons. It uses the exact policy definition as an oracle. It does **not** evaluate a learned opponent predictor or establish generalisation to unseen real-world opponents.

## State-conditional experiment

- 12 policies × 8 state strata = 96 policy-state cells.
- 86 cells produced different oracle and uniform-model actions; all 86 had a strictly positive oracle value margin.
- 10 cells were ties with the same selected action (nine wind-up recovery cells and one mixed-stochastic low-player-HP cell). These are reported as ties, not counted as positive-margin successes.
- Mean oracle-minus-uniform action-value margin across all cells: **1.3049**.
- Mean margin among action-disagreement cells: **1.4566**.
- Minimum across all cells: **0.0000**; minimum among disagreement cells: **0.1000**.

| Policy group | Cells | Mean margin | Minimum margin | Action disagreements | Ties |
|---|---:|---:|---:|---:|---:|
| stationary_stateful | 48 | 0.8481 | 0.0000 | 42 | 6 |
| non_markov | 16 | 2.0750 | 0.0000 | 14 | 2 |
| reactive | 16 | 1.3931 | 0.0000 | 15 | 1 |
| shifting | 16 | 1.8172 | 0.0000 | 15 | 1 |

## Paired trajectory experiment

- 360 paired episodes: 30 development seeds per policy across 12 policies; maximum 16 decisions per episode.
- Mean macro-averaged cumulative reward difference (policy oracle minus uniform-model policy): **12.6389**.
- Stratified policy-bootstrap 95% CI: **[11.9806, 13.2723]**.
- Pooled Wilcoxon signed-rank p-value: **6.75e-53**.
- Oracle had higher realised cumulative reward in **90.8%** of paired episodes.
- Mean cumulative oracle regret of the uniform-model policy: **20.5841**; oracle regret is zero by construction because the oracle selects the per-step argmax under the true policy distribution.

### Per-policy trajectory reward differences

| Policy | Mean oracle − uniform reward | 95% bootstrap CI |
|---|---:|---:|
| aggressive | 22.333 | [19.633, 24.833] |
| defensive | 12.233 | [10.467, 13.867] |
| evasive | 4.700 | [4.133, 5.200] |
| mixed_stochastic | 1.567 | [-2.367, 5.367] |
| random_legal | 2.433 | [1.100, 3.733] |
| pattern_non_markov | 21.967 | [18.767, 24.767] |
| cycle_non_markov | 16.000 | [13.667, 18.133] |
| reactive_counter | 4.467 | [3.699, 5.133] |
| reactive_mirror | 23.567 | [20.967, 26.067] |
| shift_aggressive_to_evasive | 11.733 | [9.767, 13.767] |
| shift_defensive_to_aggressive | 25.033 | [22.167, 27.833] |
| heldout_unseen | 5.633 | [4.700, 6.500] |

The mixed-stochastic policy interval crosses zero; this is a concrete regime where the trajectory reward advantage is not individually resolved at this sample size.

### Prediction-score comparison on identical chosen-action contexts

Both predictors are scored on the same observed response for each chosen-action context within each policy trajectory. The two trajectory policies visit different states/actions, so the two context strata are reported separately.

| Context stratum | True-policy NLL | Uniform NLL | True-policy Brier | Uniform Brier |
|---|---:|---:|---:|---:|
| Policy-oracle trajectories | 1.1685 | 1.6094 | 0.5879 | 0.8000 |
| Uniform-policy trajectories | 1.1576 | 1.6094 | 0.5814 | 0.8000 |

## Interpretation and limitations

- The broadened test supports decision relevance of exact opponent-policy knowledge in this Arena-N abstraction across the tested state/policy conditions.
- The 10 tied cells matter: in those states the oracle and uniform model choose the same action. The broad statement “oracle strictly beats uniform in every state” is therefore not supported.
- All state-grid cells where the two planners disagreed favoured the oracle, but this is an oracle benchmark, not evidence that a learned predictor can identify the true policy online.
- The trajectory reward difference is a myopic policy-oracle comparison. It is not a Bayes-optimal episode oracle, nor a comparison of the learned TRIAGE posterior against ground truth.
- The held-out policy is part of the current synthetic policy library; a frozen policy/session split and independently reviewed policy library remain necessary before confirmatory evaluation.
- The Arena-N environment remains a finite abstraction, not a Unity game implementation.

## Reproduction

Run `python -m triage.experiments.run_phase3_broader_relevance` from the repository root. Machine-readable output: `results/phase3/P3_BROADER_RELEVANCE_RESULTS.json`.
