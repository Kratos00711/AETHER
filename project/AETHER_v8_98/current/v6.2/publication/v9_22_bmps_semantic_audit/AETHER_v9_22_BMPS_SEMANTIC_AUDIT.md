# AETHER v9.22 — BMPS Candidate Semantic Audit

**Classification:** development audit; no confirmatory experiment; no new seeds.
**Audited inputs:** v9.19 one-step EVPI candidate, v9.20 paired runner, v9.21 phase-instrumented paired runner, AETHER's registered regret decomposition and estimator definitions.

## Executive decision

The v9.19 adapter is a mathematically coherent **myopic expected EVPI-reduction heuristic** for the Beta–Bernoulli metalevel state. It is not a faithful implementation of the complete AETHER THINK–PROBE–ACT policy and must not be named or reported as such. Its objective is gross expected reduction in posterior EVPI per unit computation cost, with a ratio threshold of one. It does not explicitly estimate finite-computation regret `R_comp`, and its action rule is not a multi-step Bellman planner.

**Gate outcome: NOT APPROVED as an AETHER implementation or as a confirmatory comparator.** It may continue to be used under the exact name `one_step_evpi_reduction_candidate_v919` in development-only engineering tests.

## 1. What the adapter actually computes

At public Beta posterior state `(alpha, beta)`, it estimates

`EVPI(D) = E[max_i theta_i | D] - max_i E[theta_i | D]`.

For each arm `i`, it computes the posterior-predictive expectation of the EVPI after one Bernoulli observation:

`Delta_i = EVPI(D) - [p_i EVPI(D, success_i) + (1-p_i) EVPI(D, failure_i)]`.

It selects the arm maximizing `Delta_i / cost`, only if the selected ratio exceeds one; otherwise it stops. Monte Carlo estimates use separate deterministic streams for current EVPI and each arm/outcome branch. The policy interface receives posterior parameters, cost, remaining horizon, Monte Carlo sample count and seed. It does not receive latent arm means or future potential outcomes.

This is an information-value calculation. It is not, by itself, the registered AETHER decomposition's finite-computation regret calculation.

## 2. Why `R_comp` is not represented

The project defines, at a common posterior decision state,

`R_comp(a_c;D) = max_a E[Q_a(theta)|D] - E[Q_{a_c}(theta)|D]`,

where the selected action is evaluated with the required independent policy/evaluation coupling. The decomposition module also defines the population analogue as `V_BA - V_hat`, where both values must refer to the same finite-horizon decision problem and reward convention.

The BMPS-native problem introduces a sequential metalevel control problem: choose computation actions, pay their costs, update the posterior, and eventually stop and choose an arm. For a horizon greater than one, the value of a computation depends on the continuation policy after its outcome. The v9.19 adapter instead evaluates only the expected one-step change in EVPI and uses a local cost ratio. It neither computes the optimal finite-horizon metalevel value nor evaluates its own induced policy against that optimal value.

Consequently, no `R_comp` value can be read from `expected_evpi_reduction`, `rate`, or the terminal net reward fields. Treating any of these as `R_comp` would conflate different estimands.

## 3. A defensible route to an offline `R_comp` diagnostic

A future **evaluation-only** diagnostic could define a finite-horizon Bayes-adaptive benchmark value `V_BA^H` using an exact dynamic program on tiny Beta–Bernoulli states, and estimate the candidate policy value `V_candidate^H` using independent evaluation streams under the identical horizon, cost, terminal reward, and stopping convention. Then a task-specific gap could be reported as

`R_comp^H(candidate) = V_BA^H - V_candidate^H`.

This is a policy-gap diagnostic, not a quantity currently computed by the adapter. It requires:

1. A formal proof that the exact DP solves the same finite-horizon metalevel problem and includes the same computation costs and terminal reward.
2. Candidate rollouts evaluated on independent worlds/outcome streams, not the planner's internal Monte Carlo draws.
3. A clear sign convention and uncertainty interval for Monte Carlo evaluation.
4. A separate definition of the perfect-information comparator and a proof that `EVPI + R_comp` closes under the same net/gross reward convention.
5. Explicit separation between the information value of observing latent arm outcomes and the value of computation in the metalevel control problem.

Until these conditions are met, do not publish an `R_comp` number for the BMPS adapter.

## 4. Important estimand distinction

There are two different decision layers:

- **Object-level arm selection:** choose the arm with the best latent Bernoulli mean. Posterior EVPI measures the expected benefit of knowing those means perfectly relative to choosing using posterior means.
- **Metalevel computation control:** choose which arm to sample, when to stop, and which terminal arm to select, while paying computation costs. The optimal value is a sequential decision value over computation actions.

The v9.19 heuristic uses object-level EVPI reduction to rank metalevel computation actions. That is a plausible heuristic, but it does not establish equivalence to optimal metalevel control or to the full AETHER regret decomposition.

## 5. Additional implementation observations

- The adapter's `remaining` argument is used to stop when exhausted, but does not otherwise change the one-step action ranking or continuation value. This is another reason it is not a multi-step planner.
- The ratio threshold `Delta_i / cost > 1` is an explicit heuristic convention. It is not derived from the registered AETHER policy specification in the audited files.
- Monte Carlo error can affect near-threshold decisions. A confirmatory design would need frozen precision, decision-stability criteria, and an uncertainty-aware stopping rule.
- The paired runner uses common latent worlds and per-arm potential-outcome streams, but methods are executed sequentially and their decision RNGs differ. Its shared pipeline CPU and wall time are not per-method resource totals.
- The terminal scorer uses latent `theta` only for evaluator-side reward scoring. That is appropriate for evaluation, provided the policy boundary remains enforced.

## 6. Required gate before any confirmatory use

| Gate | Status | Required evidence |
|---|---|---|
| G1: semantic mapping | **Open / not approved** | Independent domain reviewer signs off or rejects the mapping |
| G2: `R_comp` definition | **Open** | Exact finite-horizon DP benchmark and independent policy evaluation, or explicit scope-out |
| G3: reward/cost alignment | **Open** | Written proof of common gross/net reward convention and decomposition closure |
| G4: MC decision stability | **Open** | Frozen precision and near-threshold stability analysis |
| G5: resource fairness | **Open** | Per-method resource measurement or explicitly limited claims |
| G6: protocol and authorization | **Not started** | Frozen protocol, seed-disjointness audit, explicit authorization before confirmatory seeds |

## Final scope statement

The only supported claim is: **the workspace contains a development candidate that greedily selects a one-step computation by estimated expected posterior-EVPI reduction per cost in a Beta–Bernoulli metalevel task.** No evidence in this audit establishes that it is full AETHER, that it estimates `R_comp`, that it is optimal, or that it outperforms BMPS.
