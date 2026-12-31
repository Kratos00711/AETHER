# TRIAGE research design — Phase 0 proposal

## Research question

In simulation-based planning against an unknown reactive opponent, can we measure the expected decision loss due to (a) opponent-model uncertainty and (b) finite computation separately, then use this split to allocate a finite simulation budget more effectively across independent agents?

## Scope and environment

- **Implementation target:** CPython 3.13.5 (user-authorized override of the master plan's Python 3.11 default; see `docs/P0_DEVIATIONS.md`).
- **Primary domain:** repeated adversarial games with an unknown reactive opponent.
- **T1:** finite repeated game with exact Bayes-optimal dynamic programming for validation.
- **Arena-N:** multiple independent planning agents requesting decisions asynchronously while sharing a hard per-tick simulation budget.
- **Unity:** optional final visual demonstration only; not a source of core evidence.
- **Out of scope:** human-subject experiments, LLM ask-versus-act tasks, and general claims about cognition.

## Mathematical target quantities (proposal; not yet approved)

Fix a root state, a posterior over opponent model `theta`, and a common continuation policy `pi`. Let `Q_a(theta)` be the expected return after root action `a` followed by `pi` under `theta`.

`Qbar[a] = E_theta[Q_a(theta)]`

`a_B = argmax_a Qbar[a]`

`EVPI_theta = E_theta[max_a Q_a(theta)] - max_a E_theta[Q_a(theta)] >= 0`

For a particular selected root action `a_c`:

`R_comp(a_c) = max_a Qbar[a] - Qbar[a_c] >= 0`

Then:

`E_theta[max_a Q_a(theta)] - Qbar[a_c] = EVPI_theta + R_comp(a_c)`.

This is an algebraic identity once the reference policy, posterior, action set and return horizon are fixed. It is not a novelty claim.

For a stochastic finite-computation decision algorithm `A` that returns random action `ahat`, the relevant expected selection loss at a fixed posterior is:

`R_comp^A = max_a Qbar[a] - E_A[Qbar[ahat]]`.

The master plan's proposed `E[max noisy Qhat] - max E[Qhat]` expression is **not** accepted as ground-truth action-selection regret: it can be positive in a true tie where choosing either action has zero regret. Exact T1 evaluation or repeated independent planner runs with independent action-value evaluation should measure `R_comp^A`. Any alternative estimator must be compared against this target.

`CRR = R_comp_hat / (R_comp_hat + EVPI_hat)` is meaningful as a fraction only when both estimates are nonnegative and the denominator is positive. At `0/0`, return an undefined/status value; do not silently clamp estimates.

## Estimation requirements

1. Separate finite rollout execution noise from finite posterior-sample integration error.
2. Preserve covariance between paired action estimates (common random numbers): `Var(Qhat_a - Qhat_b) = Var(Qhat_a) + Var(Qhat_b) - 2 Cov(Qhat_a,Qhat_b)`.
3. Compare plug-in, split-sample/cross-fit, and nested estimators against exact T1 values over a posterior and rollout-budget grid.
4. Report bias, RMSE, interval coverage and estimator failure/undefined rate, not only a mean point estimate.
5. Treat Gaussian approximations to regret and scalar KG as modelling assumptions and test them against exact T1 one-step improvements.
6. Distinguish root-action regret under a fixed continuation policy from cumulative episode regret against the exact Bayes-optimal dynamic policy.

## Candidate claims (all hypotheses)

- C1: CRR as a diagnostic share of expected model-clairvoyance regret attributable to finite computation.
- C2: a validated coupled/sample-based estimator of opponent-model EVPI and finite-computation selection regret.
- C3: a THINK continuation/stop rule using separate uncertainty terms, beyond generic uncertainty thresholds.
- C4: a shared-budget allocator across independent agents, compared with equal split and published-style within-tree allocation.
- C5: a PROBE rule based on future reusable EVPI reduction, compared directly with IDS, BAMCP and opponent-aware planning.
- C6: a held-out predictive relationship between pilot CRR and realized compute savings.

No claim is asserted as new. The literature audit finds substantial related work across all layers.

## T1 candidate proposal

The source plan mixes two opponent models. The recommended *candidate* is a three-context categorical model: the agent has three actions; after choosing action `a`, the opponent response is drawn from context row `theta_a`, with each row independently distributed as `Dirichlet(alpha_a)`. The selected action therefore determines the observation distribution and makes a deliberate probe potentially informative. The agent observes the response and updates only the selected row. Discrete latent opponent types are deferred to an extension. The cyclic payoff matrix, symmetric Dirichlet prior and horizon 4/6/8 remain candidate values in `configs/t1_proposal.yaml`, not decisions.

A rough state-count upper bound for horizon H counts all nine response-count entries with total observations at most H: `C(H+9,9)`. At H=8 this is `C(17,9)=24310` count vectors. Multiplying by three possible previous own actions gives a conservative 72,930 combinations if previous action is independently part of the state. This is a counting bound, not a runtime benchmark; exact reachable-state count and solve time must be measured after P1 is approved.

## Arena-N and baselines

Arena-N must make opponent prediction decision-relevant; an oracle-opponent model must beat a uniform-opponent model by a prespecified margin before adaptive planners are compared. Use equal simulation budgets and equal wall-clock budgets separately. Baselines from the master plan remain: greedy posterior-predictive, expectimax, fixed-budget MCTS, Sequential Halving, KG/simple-regret adaptive, entropy threshold, LUCB-style stop, BAMCP and IDS. Allocation comparators: equal split, round robin, entropy-proportional, per-agent local adaptive with equal shares, and a reproducible published within-tree allocation baseline.

## Reporting

Use bounded language: “In the searches documented in the appendix, we identified substantial prior work on …; this audit did not establish an exact match for the narrowly specified integration.” Never write “first”, “novel” or “state of the art” based on this audit alone.
