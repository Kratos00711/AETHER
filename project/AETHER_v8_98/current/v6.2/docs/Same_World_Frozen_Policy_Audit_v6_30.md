# AETHER v6.30 — same-world frozen-policy audit

**Date:** 2026-12-02  
**Classification:** development diagnostic; not preregistered or confirmatory.

## Question

Did v6.29's poor frozen-policy transfer arise mainly because a policy trained across different latent environments cannot represent the evaluation world's instance-specific arm values? This audit trains a policy on noisy observations from the *same latent environment* and evaluates it on disjoint random streams.

## Design

- Depths: 3 and 4; reward models: correlated Gaussian and uncorrelated Uniform.
- 12 independently sampled latent environments per depth/model condition.
- Four independently trained frozen policies per environment.
- Training: 64 noisy observations per arm, using a dedicated training RNG stream; policy is computed from the estimated arm means by exact dynamic programming and then frozen.
- Evaluation: 1,024 samples per candidate state-action and method, with separate RNG streams for frozen policy, privileged oracle and persistent adaptive UCT.
- All eight height-1 PST frontier state-actions are evaluated in every policy replicate.
- UCT exploration coefficient 0.5.

This is an intentionally information-rich diagnostic: training directly samples every arm in the same latent world. It is **not** an active-learning policy and not a matched-information or matched-computation comparison with UCT. The oracle additionally uses true latent means and is privileged.

## Results

Mean absolute noise-free rollout-mean bias against exact `Q*` (192 candidate rows per method/condition):

| Depth | Reward model | Same-world frozen | Adaptive UCT | Privileged oracle |
|---:|---|---:|---:|---:|
| 3 | Correlated Gaussian | 0.01246 | 0.03008 | 0.01217 |
| 3 | Uncorrelated Uniform | 0.00115 | 0.00454 | 0.00056 |
| 4 | Correlated Gaussian | 0.01704 | 0.06197 | 0.01484 |
| 4 | Uncorrelated Uniform | 0.00127 | 0.00673 | 0.00054 |

The same-world frozen policy is much closer to `Q*` than persistent UCT in these selected conditions. Its bias is close to the privileged oracle, as expected from 64 direct observations per arm. This is evidence that v6.29's cross-world transfer failure was a major contributor to that particular frozen-policy result. It does **not** show that a deployable frozen policy can learn this information under the benchmark's normal computation budget.

## Interpretation and limitations

1. The policy has broad training access: it receives 64 direct observations from every arm. This is substantially different from UCT's sequential, path-dependent computation process. No fairness or superiority claim is warranted.
2. Each condition contains 12 latent worlds and four policy-training replicates per world. This is still a development-scale diagnostic, not a confirmatory power-calibrated experiment.
3. Evaluation uses independent random streams, but all methods are evaluated against the same latent environment within a world.
4. The reported metric is the absolute difference between the empirical noise-free rollout mean and exact `Q*`. It measures policy-induced value gap plus finite Monte Carlo error; it is not a formal confidence interval.
5. The noisy frozen-policy evaluation is retained in raw results to help separate terminal observation noise from policy-induced value error.
6. The result does not validate Gaussian likelihood assumptions for adaptive UCT returns, and it does not isolate all UCT adaptation mechanisms.

## Decision

- Retain the v6.29 negative cross-world transfer result unchanged.
- Record v6.30 as evidence that instance-specific information, rather than merely a globally transferable state-to-action mapping, is central to the continuation-policy question.
- Do not promote G4 and do not use these results to calibrate the Gaussian posterior.

## Next experiment

Move from full-arm privileged training to a **budget-matched active-learning/frozen-policy control**: train a frozen policy using only a fixed, declared number of noisy arm observations collected by a specified exploration design; evaluate on disjoint streams; compare against persistent UCT with equal observation/computation budgets. Include random-arm and uncertainty-directed training allocations as diagnostics, and report policy regret and rollout-mean bias separately.
