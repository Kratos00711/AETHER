# AETHER v6.29 — disjoint-world frozen-policy transfer audit

**Date:** 2 December 2026  
**Classification:** development diagnostic; not confirmatory or paper-scale.

## Question

Can a continuation policy trained on separate latent bandit-tree environments replace the evolving continuation behaviour of persistent UCT without evaluation-world leakage?

## Design

Script: `experiments/frozen_policy_transfer_v629.py`  
Raw row-level output: `results/dev/frozen_policy_transfer_v6_29.json`

- Depths 3 and 4; correlated-Gaussian and uncorrelated-Uniform reward models.
- For each condition, one policy is trained from 64 independent training worlds and evaluated on 16 disjoint held-out worlds.
- PST height 1; all four frontier state-actions are evaluated in every held-out world.
- 2,048 rollout samples per method and candidate.
- Frozen policy: state-wise majority vote over exact optimal-action labels in training worlds.
- Adaptive comparator: persistent UCT rollout sampler, exploration coefficient 0.5.
- Oracle comparator: exact evaluation-world optimal continuation policy; privileged diagnostic only.
- Frozen-policy noisy and noise-free returns are both recorded; the primary policy-bias comparison uses noise-free returns to avoid conflating policy error with terminal observation noise.

**Important privilege limitation:** training labels use exact latent arm means in the training worlds. This is a supervised transfer diagnostic with privileged training labels, not a deployable policy-learning algorithm. It has no held-out evaluation-world leakage, but it should not be described as an ordinary practical learner. The oracle uses evaluation-world latent means and is even more privileged.

## Results

Mean absolute bias relative to exact candidate Q* across 16 held-out environments × four candidate actions:

| Depth | Reward model | Frozen transfer policy | Adaptive persistent UCT | Privileged oracle |
|---:|---|---:|---:|---:|
| 3 | Correlated Gaussian | 0.15904 | 0.02199 | 0.00905 |
| 3 | Uncorrelated Uniform | 0.00968 | 0.00413 | 0.00044 |
| 4 | Correlated Gaussian | 0.44103 | 0.04980 | 0.00873 |
| 4 | Uncorrelated Uniform | 0.01293 | 0.00671 | 0.00036 |

Frozen-policy signed bias is negative in all four conditions. This indicates that the state-wise majority policy systematically under-values the held-out candidate Q* in this sample. It does not establish a universal negative-bias property.

## Interpretation

1. The cross-environment frozen state-to-action map transfers poorly, particularly under the correlated Gaussian latent-arm model.
2. Adaptive UCT is materially closer to Q* than this frozen transfer policy in these conditions, but still biased; this does not establish UCT calibration or superiority over canonical baselines.
3. The failure is consistent with continuation decisions depending strongly on each environment's latent arm configuration. A single majority action per state discards instance-specific information.
4. This experiment does **not** isolate UCT adaptation causally. The frozen policy changes both information available to the policy and how actions are selected. A fairer next control should use independent per-instance training observations from the same latent world, split from evaluation trajectories, then freeze the learned policy before held-out evaluation. That answers a different question from cross-world transfer and must be labelled separately.
5. Only one training-policy replicate was completed per condition. The 16 evaluation worlds provide a pilot, not definitive uncertainty quantification. The four-condition pattern should be repeated across independently trained policy replicates before inferential claims.
6. No likelihood variance is calibrated and no Gaussian posterior/VOC claim is enabled by these results.

## Validation and status

- `tests/test_frozen_policy_v629.py` plus relevant rollout/UCT regression tests: **19 passed**.
- Full integrated suite: **NOT VERIFIED**.
- No confirmatory seed manifest, preregistration, or gate promotion.
- G4 remains OPEN / NOT PASSED.

## Next experiment

Construct a separate same-world split control: for each evaluation latent environment, collect a training dataset of arm observations, learn a policy, freeze it, and evaluate on independent transition/reward RNG streams in that same latent world. Keep training and evaluation random streams disjoint and never use evaluation rewards to update the policy. Compare this instance-adapted frozen policy with persistent UCT and the privileged oracle. This distinguishes lack of cross-world transfer from the value of within-world adaptation; it still does not by itself prove the IID Gaussian likelihood assumption.
