# v6 source-level audit — 1 December 2026

## Scope

Reviewed the v6.2/v6.3 implementation of decomposition, Monte Carlo estimators, meta-action selection, BAMCP, Arena transitions, VOC and the shared allocator. This is an engineering audit, not an independent publication-level proof of canonical algorithm fidelity.

## Implemented correction in v6.3

### Non-finite decomposition inputs

`decompose()` previously checked whether EVPI and computational regret were below a negative tolerance, but NaN comparisons are false. Consequently, a NaN input could propagate into the reported components without raising an error. `bounded_reference_error()` also did not reject non-finite bounds. v6.3 now validates all value inputs and all error bounds as finite numeric values and includes regression tests.

## Findings retained as open scientific/algorithmic work

### 1. Finite-sample estimator bias

The plug-in estimators in `estimators.py` are straightforward Monte Carlo estimators, but `max(mean(q, axis=0))` is an upward-biased finite-sample estimate of the maximum posterior-mean action value. Therefore EVPI and R_comp can show finite-sample bias even when evaluation worlds are independent. Independence prevents selection leakage; it does not eliminate max-operator bias. G2 must report bias/RMSE/coverage versus exact DP across sample sizes and must not infer calibration from algebraic closure alone.

### 2. BAMCP

The current implementation root-samples one posterior model per simulation, holds it fixed along the trajectory, registers newly expanded child information states, and uses rollout after expansion. These are important properties. Remaining checks include:

- verify action-value backup and reward-prefix accounting against exhaustive trajectory enumeration on tiny trees;
- verify posterior-state identity and that distinct histories with identical sufficient statistics are correctly merged for this environment;
- inspect whether deterministic first-unvisited action ordering creates measurable finite-budget action-order effects;
- test multiple horizons, posterior count configurations, action sets and budgets;
- compare root action values, not only selected root actions, against exact DP;
- test convergence and calibration on independent roots.

The 24-instance horizon-3 exact-DP diagnostic is promising but remains a small development calibration. It is not a canonical BAMCP validation or G1 pass.

### 3. VOC

The vectorized Dynamic VOC calculation uses outer observation samples and inner posterior expected-max samples. Its nested-MC error and bias must be quantified against high-budget and deterministic toy references. Static and Dynamic VOC need paper-level numerical examples before being labelled faithful baselines. The current UCT helper in `voc.py` is a heuristic group/leaf selection procedure; it must not be described as canonical MCTS UCT without a separate fidelity review.

### 4. Meta-action selector

`choose_meta_action()` selects the highest component-reduction-per-cost rate and compares it with `cost_price`. This is a prototype policy, not a proven optimal metareasoning rule. It requires calibration of reduction estimates, cost units, opportunity costs, uncertainty-aware action selection and a matched comparison against BMPS/VOC.

### 5. Shared allocator

`allocate_shared_budget()` is a greedy marginal R_comp-per-cost allocator with a minimum-share pass and deadline filtering. The minimum-share pass is deterministic by sorted project ID and may fail to deliver the requested floor when tasks expire or the budget is insufficient. This behavior must be explicit in the API/report. The allocator is not yet evidence of fairness or learned allocation advantage; compare it against equal split, fixed prior/stake and random feasible policies and report Jain fairness, minimum share, regret reduction and unused budget.

### 6. Regret decomposition

The theorem is an algebraic identity under matched policy classes, observation structures and evaluation distributions. It does not establish that EVPI and R_comp can be estimated accurately at practical sample sizes or that the split improves meta-decisions. The mathematical note correctly keeps those empirical claims separate. Independent human review remains mandatory.

## Acceptance criteria for closing this audit

- BAMCP tiny-tree exhaustive backup test and broader exact-DP convergence ladder.
- Exact-DP Monte Carlo calibration report for all three regret quantities, with uncertainty intervals and independent RNG ledgers.
- Published toy-case reproduction for Static/Dynamic VOC.
- Canonical baseline equations/pseudocode checklist signed off by a reviewer.
- Allocator stress tests including insufficient budget, expired tasks, unequal costs and adversarial project ordering.
- End-to-end benchmark and preregistration gates passed without post-hoc threshold changes.
