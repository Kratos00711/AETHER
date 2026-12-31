# AETHER v9.23 — Exact finite-horizon BMPS reference and candidate-gap diagnostic

## Purpose
This development increment tests whether the existing exact Beta–Bernoulli metalevel dynamic program can provide a task-matched finite-horizon Bayes-adaptive reference for the v9.19 one-step EVPI-reduction candidate.

## Semantic audit
`exact_meta_dp` recursively compares STOP, whose value is the maximum posterior arm mean, against every arm computation. A computation incurs `cost`, then branches over the posterior-predictive Bernoulli success/failure probabilities, and continues with one fewer computation opportunity. The public `horizon` includes the final STOP action, so at most `horizon - 1` computations occur. The recursion is exact for independent Beta–Bernoulli beliefs with integer shape counts and the stated additive computation cost. Existing independent brute-force Bellman tests and tiny-state oracle tests cover this recurrence.

The paired evaluator scores terminal reward as the latent mean of the arm selected by maximum posterior mean, less accumulated computation costs. Conditional on the terminal posterior, the expected latent mean of that selected arm equals its posterior mean. Thus the Bellman terminal value and the evaluator's terminal score are aligned in expectation; the latter is a noisy, independent-world evaluation of the same Bayes-adaptive objective.

## What is added
- `src/aether_v6/bmps_rcomp_diagnostic_v923.py` evaluates the exact Bellman-optimal policy and v9.19 candidate on shared per-episode latent worlds and pre-generated potential outcomes.
- Each policy has independent decision randomness; evaluator latent means are not passed to either policy.
- Reports paired `V*_H - V_candidate,H`, a paired t interval, the exact initial Bellman value, and evaluation means.
- The evaluator is development-only and does not generate confirmatory seeds.

## Interpretation boundary
The reported finite-horizon gap is a task-specific Bayes-adaptive policy gap for this Beta–Bernoulli metalevel problem. It may be described as a finite-horizon `R_comp` diagnostic only with this task-specific definition stated explicitly. It is not automatically the registered general AETHER `R_comp`, and no `EVPI + R_comp` closure is claimed. The v9.19 policy remains a one-step EVPI-reduction candidate, not a full THINK–PROBE–ACT implementation.

## Gate status
- Exact Bellman recurrence: supported for the documented task and integer-count state space.
- Terminal reward/cost alignment: aligned in expectation under the specified latent-mean terminal score.
- Candidate finite-horizon gap: now estimable with independent evaluation worlds; run is development-only.
- Monte Carlo action instability: remains a limitation; no frozen precision/stability guarantee.
- General AETHER decomposition closure: not established.
- Confirmatory authorization: not granted; no confirmatory seeds generated.

**Decision:** `TASK_SPECIFIC_DIAGNOSTIC_IMPLEMENTED__NOT_APPROVED_FOR_GENERAL_AETHER_CLAIMS_OR_CONFIRMATORY_COMPARISON`.
