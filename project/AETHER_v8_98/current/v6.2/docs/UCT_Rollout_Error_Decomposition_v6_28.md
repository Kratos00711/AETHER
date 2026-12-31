# AETHER v6.28 — controlled UCT rollout-error decomposition

**Date:** 2 December 2026  
**Classification:** development diagnostic; not confirmatory and not a paper-scale replication.

## Motivation

The v6.27 audit found material finite-budget persistent-UCT rollout bias. Before changing the Gaussian likelihood, v6.28 separates quantities that can be computed exactly in the finite bandit-tree environment from quantities that still depend on UCT's adaptive search process.

## Design

Script: `experiments/uct_rollout_error_decomposition_v628.py`  
Raw row-level output: `results/dev/uct_rollout_error_decomposition_v6_28.json`

- Depths 3 and 4; correlated Gaussian and uncorrelated Uniform reward models.
- Four independently sampled latent environments per depth/model condition.
- PST height 1; every frontier state-action (four candidates) is tested in every environment.
- 4,096 samples per control; UCT exploration coefficient 0.5.
- Exact finite-tree Q* is computed from the fixed latent arm means.
- The first-transition component is computed analytically as the variance of the successor-specific optimal continuation values under the known transition probabilities.
- Oracle continuation controls use the exact latent-world optimal policy, with and without terminal observation noise.
- Persistent adaptive UCT is measured with the existing sampler on the same fixed environment and candidate.

**Oracle caveat:** the oracle policy sees the evaluation world's latent arm means. It is a privileged diagnostic reference only, not a fair learned-policy baseline and not a deployable policy. It must not be used for tuning or claims of algorithmic superiority.

## Results

| Depth | Reward model | Mean absolute adaptive-UCT bias vs Q* | Mean absolute oracle Monte Carlo gap | Mean first-transition value variance | Mean adaptive-UCT sample variance |
|---:|---|---:|---:|---:|---:|
| 3 | Correlated Gaussian | 0.00649 | 0.00580 | 0.17843 | 0.33607 |
| 3 | Uncorrelated Uniform | 0.00315 | 0.00026 | 0.00031 | 0.01105 |
| 4 | Correlated Gaussian | 0.04731 | 0.01112 | 0.16581 | 0.54159 |
| 4 | Uncorrelated Uniform | 0.00850 | 0.00029 | 0.00010 | 0.01154 |

The oracle noisy/noiseless controls are also retained row-by-row in the JSON, alongside the specified terminal observation-noise variance.

## Interpretation and limits

1. The exact first-edge successor-value variance is a distinct source of rollout variability. It is not the same thing as terminal observation noise and should not be folded blindly into a likelihood variance for latent Q*.
2. The oracle controls' mean errors are small relative to the adaptive-UCT depth-4 correlated-Gaussian bias in this development design. This supports investigating finite-budget policy/search bias rather than treating terminal observation noise as the sole explanation.
3. The oracle control does **not** isolate UCT adaptation causally: it changes the continuation policy to a privileged optimal policy. It is a diagnostic anchor, not the required frozen-policy control.
4. v6.28 does not yet separately identify rollout-policy randomness versus tree adaptation. The next experiment must train/freeze a policy on independent training worlds, then evaluate it on disjoint worlds, and compare it with persistent adaptive UCT under matched transition/reward sampling.
5. Four environments per condition and 4,096 samples per candidate are development-scale only. No nominal coverage or paper-level inference is claimed.
6. No Gaussian posterior likelihood is declared calibrated by these results. No variance inflation or bias correction is applied.

## Validation

- `tests/test_rollout_decomposition_v628.py`, `tests/test_uct_rollout_sampler_v626.py`, `tests/test_rollout_diagnostics_v627.py`: **13 passed**.
- `python -m compileall -q src tests`: checked after implementation (see current status).
- Full integrated suite remains **NOT VERIFIED**.
- G4 remains OPEN / NOT PASSED. No confirmatory seeds, preregistration, or gate promotion.

## Next controlled experiment

Implement a frozen-policy control learned only on independent training environments. Evaluate on held-out latent environments with matched random transition/reward streams. Compare (a) persistent adaptive UCT, (b) frozen learned policy, (c) privileged oracle policy, and (d) exact Q* expectation. Report policy-value gap, within-policy rollout variance, between-environment variation, and adaptive-tree trajectory drift separately. Then vary UCT budget/exploration and all frontier leaves. Only after mean calibration should likelihood variance and posterior interval/VOC ranking be revisited.
