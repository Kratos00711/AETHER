# TRIAGE P4 — Decomposition-aware THINK router

## Purpose
P4 implements the master-plan THINK stage on Arena-N. It reuses the P2
Dirichlet posterior concepts through the contextual six-row Arena-N opponent
model. It does not implement PROBE; PROBE remains P6.

## Decomposition
For posterior samples theta and legal boss actions:
- Raw EVPI is estimated as E_theta[max_a Q_a(theta)] - max_a E_theta[Q_a(theta)].
- Computational regret is estimated by selecting an action using a finite
  posterior-predictive rollout sample and scoring it against exact
  posterior-predictive mean action values.
- P4 calls the shared P2 `crr_diagnostics` helper. It preserves raw EVPI,
  clips only negative finite-sample EVPI for operational CRR, rejects negative
  computational regret, and flags the zero/zero operational fallback.

## THINK index
The canonical Arena-N implementation estimates an action-specific one-batch
knowledge-gradient (KG) value by Monte Carlo: sample a candidate batch for each
legal action from the posterior-predictive categorical outcome distribution,
update the action's sample-mean value estimate, compute expected improvement
in the maximum posterior-predictive action estimate, and divide by batch cost.
An exact enumerator for the same finite-batch sample-mean estimator is available
for batch sizes up to six and is used as a validation/reference path. This is
not a full Bayesian posterior-update KG and is not claimed equivalent to the
Gaussian closed-form expression in the master plan. The router discounts the
best KG index by CRR before comparing it with lambda_c in cost-penalised mode.
This is a myopic value-of-computation heuristic, not an exact Bayes-optimal VOI
calculation.

## Modes and safety
- `cost_penalised`: continue while THINK index exceeds lambda_c.
- `budget_constrained`: continue while index is positive and hard budget remains. In this mode, any positive CRR multiplier leaves the positivity stop test unchanged; CRR magnitude affects cross-agent ranking in P5 and affects stopping in cost-penalised mode.
- Each batch evaluates one selected legal action; actual simulation cost is
  `batch_size`. The selected action is the one with the highest action-specific
  KG per simulation.
- No partial batch is started if the remaining budget cannot cover it.
- If the budget cannot cover one minimum batch, use posterior-predictive
  greedy fallback and log the reason.
- The router returns ACT only. It does not implement PROBE or claim that
  uncertainty about the opponent can be removed by computation.

## Acceptance
Unit tests check deterministic behavior, legal actions, non-negative
decomposition, budget limits, below-minimum fallback, and index monotonicity
under increased computation. `run_phase4_think_validation.py` compares P4
against B5 and B6 on development seeds only. Performance superiority is a
separate empirical gate and is not inferred from unit tests.


## Approved estimator convention and follow-up
The CRR edge-case convention is shared with P2 and documented in
`docs/DECISION_RECORD_2026-11-28.md`. Exact finite-batch KG comparisons and
the controlled cost-penalised CRR/threshold investigation are reported in
`docs/phase4/PHASE4_DEVELOPMENT_INVESTIGATION_REPORT.md`. The canonical λ
setting is not frozen by that development investigation.
