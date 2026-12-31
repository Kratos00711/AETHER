# AETHER framework claim-to-code review

Review scope: active `current/v6.2` implementation, the retained Track B v4 frozen source, and existing tests/results. This is a source/evidence review, not independent validation.

## Current AETHER candidate

`src/aether_v6/aether_bmps_adapter_v919.py` explicitly implements a **one-step expected-EVPI-reduction heuristic**. At each state it estimates current EVPI and expected post-computation EVPI for each arm, selects the largest reduction/cost ratio if it exceeds one, and otherwise stops. The action rule is horizon-invariant for positive remaining horizons; the horizon only forces STOP at zero. Monte Carlo feature estimates use separate deterministic substreams from an integer seed. The candidate does not optimize a multi-step Bellman value. Existing stability evidence reports action instability near ties even at large sample counts.

`src/aether_v6/bmps_rcomp_diagnostic_v923.py` compares that one-step candidate to exact Bayes-adaptive dynamic programming on a specified finite-horizon Bernoulli task. Its estimand is task-specific `V*_H - V_candidate,H`, not the project's general R_comp. The existing result is development-only (128 episodes) with a paired 95% interval spanning zero, and explicitly makes no EVPI + R_comp closure claim. The new optional manifest-binding path controls world, potential-outcome, exact-policy, and candidate-policy roots for development diagnostics.

## What exists elsewhere in the code

- `decomposition.py` algebraically defines EVPI, computational regret, and total regret from values for the same finite-horizon problem. It documents the value relationship and checks negative components; algebraic closure alone does not validate value estimation, policy compatibility, or reference error.
- `policy.py` can choose between supplied `rcomp` compute actions, `evpi` information actions, and ACT/stop using expected reduction per common cost unit. It relies on callers to provide correctly estimated marginal reductions and caps. The BMPS one-step adapter invokes this selector only with EVPI-reduction actions.
- `allocator.py` implements a greedy shared budget across project-local R_comp tasks, with deadlines, minimum shares, budget checks and Jain fairness reporting. It does **not** implement a validated cross-component EVPI/R_comp allocation rule and its docstring expressly says reductions are absolute R_comp, not CRR.
- `arena_chain.py` has a finite-horizon synthetic chain with probe, prepare, invest, harvest actions and a depth-limited Bellman computation. It is a synthetic multi-step testbed, not evidence that the AETHER BMPS comparator itself has multi-step information gathering or action selection.
- Track B v4 `model.py` and `allocator.py` define a different finite parity benchmark with an exact dynamic program and a narrow regret decomposition. Its identities and tests do not establish general AETHER claims.

## Requested concepts: status and missing evidence

| Concept | Current evidence | Remaining work before a claim |
|---|---|---|
| THINK–PROBE–ACT | Generic selector API can compare supplied compute/probe reductions with ACT; arena chain has synthetic probes. | Implement a single end-to-end, role-separated AETHER policy that estimates both components and chooses compute/probe/act under a shared protocol; compare against appropriate exact/reference policies. |
| EVPI vs finite-computation regret | `decomposition.py` defines the same-problem decomposition; BMPS diagnostic estimates a finite-horizon candidate gap. | Validate oracle/policy class compatibility, estimator bias/error, reference accuracy, independent latent-world evaluation, and closure on calibrated tasks. |
| CRR | No executable computation-reducibility-ratio metric or tested estimator was found in active `src/aether_v6`; allocator explicitly uses absolute R_comp reduction instead. | Define units, denominator, behavior near zero/infinite values, and an estimator; add exact synthetic checks and failure handling. |
| Adaptive stopping | BMPS one-step rule stops on nonpositive/under-cost reduction; Track B has a narrow adaptive-stopping case. | Validate statistical error near thresholds, sequential error control, ties, and horizon/resource effects. Do not generalize current rule. |
| Information gathering | Selector supports an EVPI component; arena chain synthetic probes exist. | Connect real information actions and evaluation worlds to an end-to-end AETHER experiment with matched costs and leakage tests. |
| Shared budgets | Greedy project-local R_comp allocator exists. | Validate its objective and allocation regret against exact/shared-budget oracles; add cross-component semantics, uncertainty, fairness and resource parity. |
| Multi-step behavior | Exact BMPS and arena-chain references exist as benchmarks; the current AETHER comparator is one-step. | Implement and test a genuinely multi-step AETHER policy and evaluate on preregistered finite synthetic tasks. |
| Help/failure/no-benefit regimes | Exact/oracle and bounded synthetic domains exist. | Predefine regimes; compare failures and ties under paired development seeds; report where the candidate loses, ties, or provides no benefit. Independent review remains needed. |

## Safe checks run

The active framework test group (`test_decomposition.py`, `test_decomposition_validation_v63.py`, `test_policy.py`, `test_allocator.py`, `test_arena_chain.py`, and `test_probe_semantics.py`) passed **37 tests**. This validates code-level invariants only, not scientific claims or publication readiness.

## Decision

Do not describe the currently implemented BMPS candidate as the complete THINK–PROBE–ACT framework. Existing EVPI/regret code and synthetic probe/allocator prototypes are useful components, but no end-to-end evidence currently joins them into the requested scientific contribution. This review does not close any Stage 2 gate, substitute for external review, or authorize confirmatory work.
