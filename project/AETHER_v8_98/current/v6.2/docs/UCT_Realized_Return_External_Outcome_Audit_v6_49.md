# AETHER v6.49 — Non-oracle realized-return diagnostic

**Classification:** development-only construct-validity audit. It reuses the verified v6.44 latent worlds and frozen UCT policy maps, but evaluates those policies with fresh, independent evaluation RNG streams. It is not an independent world replication, not confirmatory, and does not promote any research gate.

## 1. Why this audit was run

v6.48 found incremental held-out prediction of oracle action mismatch, but its outcome requires privileged latent-world labels. v6.49 asks whether peer disagreement also contains information about a non-oracle performance measure: sampled terminal reward obtained by independently rolling out each frozen candidate first action and its extracted continuation policy.

The outcome is the mean realized terminal reward over the four candidate state-action leaves for each UCT run. The simulator uses the fixed latent world to generate reward samples, but the predictive outcome is not an oracle action label, exact regret, Bellman gap, or optimal-action mismatch.

## 2. Design and provenance

| Item | Value |
|---|---:|
| v6.44 checkpoint units | 1,152 / 1,152 hash-verified |
| Candidate records / policy maps | 36,864 / 36,864 |
| Run-level records | 9,216 |
| Depth × reward × exploration conditions | 12 |
| Worlds per depth × reward stratum | 96 |
| Search replicas per world × coefficient | 8 |
| Evaluation episodes per candidate policy | 512 |
| Total policy evaluation episodes | 18,874,368 |
| Distinct evaluation RNG streams | 1,536 |
| Evaluation/search seed overlap | 0 |

The v6.44 exploration grid `{0.5, sqrt(2), 2.0}` was unchanged. No UCT search was rerun, no search parameter was selected, and no confirmatory search seed manifest was generated. Evaluation draws are domain-separated from the v6.44 search seed ledger and use common random numbers across policy maps for the same world/candidate leaf.

## 3. Predictive comparison

The same baseline and extended OLS specifications were retained:

- Baseline: tree-node count, search wall-clock time, and visited-state coverage.
- Extended: baseline plus leave-one-run-out peer policy disagreement.
- Five-fold grouped-by-world cross-validation; all eight runs from a world remain in one fold.
- Predictors standardized using training-fold means and standard deviations; intercept included; no outcome clipping.
- 2,000 paired world-cluster bootstrap draws for RMSE improvement, conditional on the fitted cross-validation models.

### Cell-level results

| Depth | Reward model | c | Baseline RMSE | + disagreement RMSE | Relative RMSE reduction | Paired 95% interval for RMSE improvement |
|---:|---|---:|---:|---:|---:|---:|
| 3 | correlated gaussian | 0.5 | 0.684686 | 0.682230 | 0.36% | [-0.020918, 0.024429] |
| 3 | correlated gaussian | 1.414 | 0.702618 | 0.706649 | -0.57% | [-0.011639, 0.002724] |
| 3 | correlated gaussian | 2 | 0.684312 | 0.690396 | -0.89% | [-0.011771, -0.001039] |
| 3 | uncorrelated uniform | 0.5 | 0.011561 | 0.011529 | 0.27% | [-0.000120, 0.000183] |
| 3 | uncorrelated uniform | 1.414 | 0.011819 | 0.011763 | 0.47% | [-0.000181, 0.000254] |
| 3 | uncorrelated uniform | 2 | 0.011936 | 0.011682 | 2.13% | [-0.000023, 0.000551] |
| 4 | correlated gaussian | 0.5 | 0.627866 | 0.614416 | 2.14% | [-0.004284, 0.033482] |
| 4 | correlated gaussian | 1.414 | 0.630661 | 0.620649 | 1.59% | [-0.018445, 0.034136] |
| 4 | correlated gaussian | 2 | 0.613619 | 0.619852 | -1.02% | [-0.017528, 0.003593] |
| 4 | uncorrelated uniform | 0.5 | 0.008283 | 0.008109 | 2.10% | [-0.000009, 0.000352] |
| 4 | uncorrelated uniform | 1.414 | 0.008226 | 0.007916 | 3.76% | [0.000107, 0.000515] |
| 4 | uncorrelated uniform | 2 | 0.008427 | 0.008168 | 3.08% | [0.000051, 0.000494] |

The equal-weighted macro-average relative RMSE reduction across the 12 fixed cells was **1.12%**, with a stratified paired world-cluster bootstrap 95% interval of **[0.32%, 1.95%]**. This aggregate is exploratory and was not a pre-registered acceptance statistic.

The point estimate improved in 9 of 12 cells and worsened in 3. Cell-wise intervals were mixed: only a small subset excluded zero, and one cell showed a negative improvement interval. No universal condition-level benefit is established.

## 4. Evaluation Monte Carlo precision

At 512 episodes per candidate policy, the mean per-run evaluation Monte Carlo standard error was approximately 2.0–2.5% of run-to-run outcome SD in correlated-Gaussian cells, but approximately 19.5–27.6% in Uniform cells. Thus, 512 episodes materially reduced evaluation noise versus the 128-episode pilot, but Uniform-cell measurement error is still non-negligible. A future confirmatory design must predeclare a precision target or use a measurement-error-aware model; 512 must not be assumed sufficient.

## 5. Interpretation

This audit gives a qualified result:

- Peer disagreement showed a small positive macro-average predictive lift for the non-oracle realized-reward outcome in this reused benchmark dataset.
- The average lift was modest (about 1.12% relative RMSE reduction) and heterogeneous across conditions.
- The result is weaker and less uniform than v6.48's oracle-mismatch prediction result.
- The positive macro interval is conditional on the fitted grouped-CV models and is exploratory, not confirmatory.

The correct conclusion is **not** that disagreement is a validated deployment diagnostic. The evidence only justifies carrying the hypothesis into an independently reviewed fresh-world design.

## 6. Methodological qualifications and repairs required

1. **No independent worlds:** all policies and latent environments come from v6.44. Fresh evaluation RNG does not create an independent replication.
2. **Outcome aggregation:** each run's score equally averages four candidate state-action leaves. This is a diagnostic aggregate, not necessarily the value of a single deployed root decision. A reviewer must assess whether candidate-level outcomes or an occupancy-weighted estimand is more appropriate.
3. **Peer-run cost:** disagreement requires eight UCT runs in the same world/coefficient. The current predictor does not charge the full eight-run wall-clock/compute cost. Operational utility cannot be claimed until this cost is measured and compared.
4. **Monte Carlo error:** Uniform-cell evaluation standard errors remain material at 512 episodes. Increase the evaluation budget or use a validated measurement-error model based on a predeclared precision rule.
5. **Bootstrap scope:** the bootstrap resamples held-out worlds but does not refit each fold model. Its interval is conditional on the fitted CV models and omits training-sample/model-refitting uncertainty.
6. **Multiplicity:** 12 cell-wise intervals are exploratory and unadjusted. The macro-average is also exploratory because it was not preregistered.
7. **Simulation scope:** terminal rewards are sampled from the benchmark simulator's latent world. This is closer to an observable outcome than oracle mismatch, but it is not a real deployment study.
8. **No causal claim:** predictive lift does not show that reducing disagreement improves decisions. That requires a separately randomized disagreement-guided intervention.

## 7. Independent fresh-world study: required design decisions

Before any confirmatory seed generation:

1. Obtain independent statistical review of the v6.46–v6.49 estimands, common-support disagreement, grouped validation, bootstrap, and outcome aggregation.
2. Freeze the primary non-oracle outcome and its aggregation across candidate leaves.
3. Separate model-development worlds from locked confirmatory test worlds; no test-world outcomes may be used to fit or select the model.
4. Preserve the depth, reward-model, and exploration grid unless an independent review justifies a protocol amendment before data collection.
5. Predeclare one primary aggregate estimand, condition-level secondary analyses, and a multiplicity procedure.
6. Set sample size using a precision/power analysis for the realized-return outcome, not the v6.43/v6.44 oracle-regret precision calculation.
7. Predeclare evaluation-rollout precision and account for the cost of all eight peer search runs.
8. If the paper claims causal benefit, add a randomized intervention comparing disagreement-guided allocation/search against a matched control.

**No confirmatory seeds are authorized by this audit.** The v6 master-plan gate rules remain in force; G0 review and the applicable G1–G5 requirements must not be bypassed.

## 8. Reproduction

From `current/v6.2`:

```bash
PYTHONPATH=src python experiments/uct_realized_return_external_outcome_v649.py --episodes 512
PYTHONPATH=src python -m pytest -q tests/test_uct_policy_evaluation_v649.py tests/test_uct_disagreement_predictive_value_v648.py
```

Raw result: `results/dev/uct_realized_return_external_outcome_v6_49.json`.
128-episode pilot retained as `results/dev/uct_realized_return_external_outcome_v6_49_128ep_pilot.json`.

## 9. Validation

- New v6.49 tests plus v6.48 regression tests: 11 passed.
- Relevant UCT regression group (v6.39–v6.49, including checkpoint, policy, inference and coverage tests): 38 passed.
- `compileall` over `src`, `tests`, and `experiments`: passed.
- v6.49 package manifest: 1,475/1,475 files verified; zero mismatches.
- v6.49 workspace manifest: 3,379/3,379 files verified; zero mismatches.
- v6.44 checkpoint hashes: 1,152/1,152 verified.
- Evaluation/search seed overlap: 0.
- Full integrated package suite: **NOT VERIFIED**; the execution harness interrupted the run before completion.

## 10. Gate status

No gate promoted. G0 external review remains outstanding; G1 remains NOT PASSED; G2/G3/G5 remain OPEN; G4 remains OPEN / NOT PASSED; G6 remains not frozen. No confirmatory seed manifest or confirmatory run was created.
