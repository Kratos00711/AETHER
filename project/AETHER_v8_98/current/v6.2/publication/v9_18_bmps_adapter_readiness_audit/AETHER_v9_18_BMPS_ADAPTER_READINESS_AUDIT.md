# AETHER v9.18 — BMPS-native adapter readiness audit

**Date:** 2026-12-06  
**Base archive:** v9.17 Track B confirmatory workspace  
**Active branch:** `current/v6.2`  
**Classification:** implementation/test audit; no AETHER-vs-BMPS performance experiment  
**Decision:** NO-GO for confirmatory AETHER-vs-BMPS comparison until an AETHER policy adapter is implemented and independently validated.

## 1. Objective

Prepare the BMPS-native Bernoulli metalevel comparison without changing the BMPS task, action semantics, horizon, observation model, terminal objective, or resource accounting. The intended comparison is AETHER versus the BMPS feature-linear policy on shared held-out task instances.

## 2. Reproducible software validation

Executed in the extracted v9.17 `current/v6.2` source tree:

```text
python -m pytest -q tests/test_bmps*.py

107 passed, 1 warning in 7.26s
```

The single warning is a scikit-learn Gaussian-process `ConvergenceWarning`: the fitted `WhiteKernel` noise level reached its lower bound (`1e-5`) in the existing protocol partition test. It did not fail the test suite.

This is focused BMPS regression coverage only. It is not the full repository suite and is not evidence of comparative performance.

## 3. What exists in the archive

- `src/aether_v6/bmps.py`: BMPS feature-linear policy, multi-arm Bernoulli state, posterior feature calculations, episode runner, and exact metalevel DP implementation.
- `src/aether_v6/bmps_protocol.py`: budget-separated BO training, shortlist selection, and held-out evaluation protocol.
- `src/aether_v6/bmps_pipeline_v691.py`: phase-aware pipeline integration with explicit episode runner and phase hooks.
- `src/aether_v6/bmps_paper_reference_v755.py`: independent Bellman reference for small Bernoulli metalevel instances.
- `src/aether_v6/bmps_dqn_v663.py`: a separately labelled DQN implementation variant.
- Existing tests: 107 BMPS-focused tests passed in the current environment.

## 4. Critical missing comparator component

A source search across `src/aether_v6` and `tests` found no implemented AETHER policy adapter for the BMPS Bernoulli metalevel environment. The archive contains the BMPS policy and reference algorithms, but no method that takes the same Beta-Bernoulli posterior state and legal computation actions and chooses actions using the registered AETHER THINK–PROBE–ACT / information-versus-computation decision rule.

Therefore:
- BMPS vs exact DP would be a BMPS-versus-optimal-reference validation, not AETHER vs BMPS.
- BMPS vs DQN would be a BMPS-vs-DQN variant comparison, not AETHER vs BMPS.
- A new adapter cannot be silently labelled AETHER without a documented derivation from the framework's registered decision rule and a semantic review.

## 5. Preserved BMPS protocol facts and limitations

The existing protocol defaults encode:
- arms `k = 2..5` in the canonical grid;
- total metalevel horizon `h = 25`, with at most 24 computation actions and a mandatory STOP;
- 10 BO proposals with 1,000 training episodes each;
- five shortlisted candidates;
- 5,000 shortlist episodes, with unresolved `per_candidate` versus `pooled_total` interpretation represented explicitly;
- 2,000 held-out test episodes per condition;
- GP kernel, acquisition, candidate pool, and feature Monte Carlo settings as declared implementation choices where not source-specified.

The protocol's own classification is `development_replication_not_confirmatory`. The existing smoke record uses tiny budgets and explicitly disclaims performance claims.

The existing horizon-25 exact-DP feasibility audit gives analytical state upper bounds and linear extrapolations, not measured full-horizon execution. Its estimates caution against scheduling the current Python LRU-cache exact DP at `h=25` for larger arm counts without a separate memory/runtime budget or a re-engineered solver.

## 6. Required work before any AETHER-vs-BMPS run

1. Write a formal AETHER-to-BMPS adapter specification defining the AETHER state representation, information quantities, computation-value estimate, stopping condition, and action-selection rule on the exact Beta-Bernoulli metalevel MDP.
2. Demonstrate that the adapter uses only policy-visible posterior state and never latent arm means or future observations.
3. Validate the adapter on deterministic toy states against the independent Bellman reference and hand-computable one-step cases.
4. Establish that the adapter and BMPS receive identical priors, observation streams, legal actions, horizon, computation costs, terminal reward, and per-episode evaluation seeds.
5. Resolve the shortlist budget ambiguity as two declared protocol variants or obtain authoritative source clarification; do not silently choose one.
6. Freeze tuning/validation/test separation, BO implementation variants, MC feature budget, resource caps, primary estimand, exclusions, and multiplicity plan.
7. Run a non-confirmatory adapter smoke test with auditable phase/resource records.
8. Obtain independent semantic review and explicit authorization before generating confirmatory seeds.

## 7. Current decision

**No AETHER-vs-BMPS performance experiment was executed in v9.18.** No confirmatory seed manifest, comparative score, confidence interval, runtime superiority claim, or gate promotion was created.

The 107 passing tests establish that the existing BMPS implementation and its current test-covered interfaces execute successfully in this environment. They do not establish that an AETHER adapter exists or that BMPS has been faithfully reproduced at paper scale.

## 8. Next engineering increment

Implement and test the AETHER Bernoulli-metalevel adapter as a separately versioned component. Keep BMPS code unchanged. Add deterministic semantic tests, policy-information-boundary tests, shared-stream pairing tests, and resource accounting before any benchmark-scale execution.
