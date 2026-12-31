# Track B Stage 1 — Stateful Arena-Deep v2 status report

**Status date:** 30 November 2026  
**Classification:** development-only; no confirmatory outcomes.

## 1. Implemented testbed

`src/triage_b/arena_deep_stateful.py` implements a finite-horizon, two-context Beta-Bernoulli environment. Its public state contains posterior pseudo-counts, an investment bitmask, and remaining time. The action set includes:

- `probe(i)`: pay a probe cost and observe a Bernoulli outcome for context i;
- `invest(i)`: pay an investment cost and set a persistent investment bit;
- `harvest(i)`: receive a success reward determined by whether context i has been invested, and observe an outcome.

The environment owns the latent context success probabilities. Planner interfaces receive public state and posterior counts, not the true latent parameter.

## 2. Implemented methods

- Exact finite-horizon Bayes-adaptive dynamic programming for the declared Beta-Bernoulli update model.
- B1 exact one-step posterior-mean greedy baseline.
- Depth-d posterior-predictive expectimax with B1 continuation evaluator.
- Posterior-sampled full-trajectory root-action planner: sample a latent model, force a candidate root action, simulate observations and state transitions, and replan using private posterior samples with exact known-parameter finite-horizon continuation optimization.

The posterior-sampled planner is not described as canonical BAMCP. It is a specified posterior-sampled contingent-replanning method for this finite testbed.

## 3. Exact-DP feasibility

Development benchmark on this runtime for a two-context instance:

| Horizon | Reachable states | Runtime (seconds) |
|---:|---:|---:|
| 4 | 155 | 0.0010 |
| 8 | 1,365 | 0.0083 |
| 16 | 15,657 | 0.1605 |
| 32 | 210,001 | 1.8985 |

These are machine-specific observations, not general complexity guarantees.

## 4. Development G1 v3 result

The corrected expected-policy-value evaluation used 32 tuning and 32 held-out development roots, three heterogeneous agents, and eight outcome replications per held-out root-agent-method. Each root defines a latent parameter vector; repeated outcome replications estimate conditional policy return. The analysis uses paired root clusters and a bootstrap interval.

- Posterior-sampled planner versus B1: mean normalized-regret improvement 0.32036; 95% paired root-cluster bootstrap CI [0.28620, 0.35380]; one-sided sign-flip p=0.00010.
- Posterior-sampled planner versus tuned expectimax: mean improvement -0.01432; 95% CI [-0.03311, 0.00554]; one-sided p=0.91631.
- Registered G1 requires at least 0.02 improvement and a favorable interval/test against both comparators. Therefore **G1 failed against expectimax** and is not passed overall.

This was development-only, not confirmatory. Inner Monte Carlo uncertainty was not separately nested in the root bootstrap.

## 5. Audit and v4 redesign

The v3 audit found:

1. Tuning metric mismatch: expectimax configurations were ranked by raw return while posterior-sampled configurations were ranked by normalized return.
2. Fractional pseudo-count updates in two agents were not the ordinary conjugate Beta-Bernoulli posterior under the stated generative model.
3. Eight conditional outcome replications left inner Monte Carlo uncertainty.

The v4 redesign was declared before inspecting any v4 performance summaries:

- set all learning rates to 1.0, coherent with the Beta-Bernoulli observation model;
- use the same normalized-return tuning metric for all candidate methods;
- compare expectimax depths {1,2} and posterior-sampled trajectory counts {16,32};
- retain eight held-out outcome replications after an initial M=64/16-replication run proved too costly and was stopped before producing/inspecting summary metrics;
- retain delta_nec=0.02, the development root partition, and the paired root-cluster inference rule.

The partial interrupted checkpoint is preserved separately and excluded from the revised v4 run. The revised v4 checkpoint and log are `results/trackB/dev/g1_stateful_v4_checkpoint.json` and `results/trackB/dev/g1_stateful_v4.log`.

## 6. Validation

Latest TrackB-local test suite: **26 passed**. The v4 runner and stateful planner modules pass Python compilation. Tests cover delayed-investment behavior, explicit probe/invest transitions, exact expectimax agreement at full depth on a small instance, posterior-sampled planner determinism/legal actions, private planner API, and seed stream separation.

## 7. Remaining work

- Complete and inspect the v4 development run; do not call it confirmatory.
- If G1 still fails, do not proceed to a confirmatory claim of multi-step planner necessity. Continue with estimator calibration (G2), allocator headroom (G3), baseline fidelity (G4), power/runtime (G5), and freeze integrity (G6) only where the corresponding prerequisites are met.
- No confirmatory seed manifest exists. No confirmatory seeds have been generated or consumed.
