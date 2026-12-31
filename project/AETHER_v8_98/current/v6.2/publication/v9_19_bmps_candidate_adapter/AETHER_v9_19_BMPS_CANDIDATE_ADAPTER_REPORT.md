# AETHER v9.19 — BMPS-native candidate adapter implementation

**Date:** 2026-12-06  
**Base:** v9.18 complete-history archive  
**Active branch:** `current/v6.2`  
**Classification:** development adapter candidate; semantic review pending  
**Confirmatory status:** NOT AUTHORIZED / NOT RUN

## 1. Engineering objective

Implement a first AETHER-side decision adapter for the BMPS Beta-Bernoulli metalevel task while leaving the BMPS implementation unchanged. The adapter must consume only the public Beta posterior, computation cost, and remaining computation horizon.

## 2. Implemented candidate rule

For each arm `i`, estimate the current posterior EVPI:

`EVPI(alpha,beta) = E[max_j theta_j | alpha,beta] - max_j E[theta_j | alpha,beta]`.

For the two possible outcomes of computing arm `i`, update only its Beta posterior:
- success: `alpha_i <- alpha_i + 1`;
- failure: `beta_i <- beta_i + 1`.

Use the posterior-predictive success probability `p_i = alpha_i/(alpha_i+beta_i)` to estimate expected post-computation EVPI. The candidate marginal information value is:

`Delta_EVPI_i = EVPI(current) - [p_i EVPI(success_i) + (1-p_i) EVPI(failure_i)]`.

Select the arm maximizing `Delta_EVPI_i / cost`, but only when the ratio exceeds 1. Otherwise STOP. This is a one-step, EVPI-reduction policy operationalization using AETHER's existing `MetaActionValue` and `choose_meta_action` selector.

## 3. Important scientific boundary

This is **not yet a full AETHER implementation**. It is a candidate BMPS-task adapter for one-step EVPI reduction. It does not separately estimate finite-computation regret (`R_comp`), does not implement a multi-step value-of-computation planner, and does not establish that this operationalization is the uniquely registered AETHER rule.

It also uses Monte Carlo EVPI estimates; the candidate's action selection can be affected by estimation noise. The current implementation uses deterministic, domain-separated random streams for reproducibility. A confirmatory design must freeze Monte Carlo precision and quantify decision instability before seeds are generated.

Accordingly, it must not be described as “AETHER beats BMPS” or as a canonical reproduction until independent semantic review accepts the mapping.

## 4. Information boundary and horizon

The adapter receives only:
- public Beta shape parameters `alpha`, `beta`;
- computation cost;
- remaining computation count;
- declared Monte Carlo sample count and adapter seed.

It does not receive latent arm means, future Bernoulli outcomes, evaluator rewards, or BMPS internal weights. The final STOP action is implicit: returned `action=None` when the horizon is exhausted or no candidate has positive net value. The runner integration and shared-stream coupling are not yet implemented.

## 5. Validation

Executed command:

`python -m pytest -q tests/test_aether_bmps_adapter_v919.py <all tests/test_bmps*.py>`

Result:

`118 passed, 1 warning in 6.88s`

The single warning is the existing scikit-learn Gaussian-process `WhiteKernel` noise-level convergence warning in `test_bmps_protocol_v616.py`; it did not fail tests.

Additional checks:
- Python bytecode compilation of the new adapter and test module: passed.
- Reproducibility with fixed posterior state and seed: tested.
- Invalid posterior/cost/horizon/sample/seed inputs: tested.
- Zero remaining computations returns STOP: tested.
- One-step EVPI reduction compared against the BMPS `VOI1` feature and independent Bellman DP on a small state: tested within declared Monte Carlo tolerance.
- One development smoke invocation: returned `COMPUTE_ARM_0` for a symmetric two-arm state, estimated EVPI reduction `0.08635589`, reduction/cost `8.635589`. This is a single-state software smoke, not a comparative result.

## 6. What remains before BMPS comparison

1. Independent reviewer must accept or reject the proposed mapping from AETHER's EVPI/R_comp decomposition to the BMPS-native computation action.
2. Decide whether AETHER must explicitly model `R_comp` in this environment or whether the BMPS-native task only supports the one-step EVPI candidate.
3. Implement runner-level shared potential outcome streams so BMPS and AETHER see the same latent worlds and per-arm Bernoulli outcomes without action-order coupling.
4. Freeze candidate policy Monte Carlo precision, decision-stability diagnostics, horizon semantics, and resource accounting.
5. Integrate the adapter with the phase-aware pipeline and run development smoke tests through the actual shared runner.
6. Resolve the BMPS shortlist-budget ambiguity and other protocol implementation variants.
7. Freeze analysis and obtain explicit authorization before confirmatory seed generation.

## 7. Current gate decision

**NO-GO for confirmatory AETHER-vs-BMPS performance evaluation.** v9.19 creates the first candidate AETHER-side decision rule and validates its local mathematics and information boundary. It does not execute a head-to-head benchmark, generate confirmatory seeds, or support any performance/superiority claim.

The BMPS implementation and all historical evidence remain unchanged. Active branch remains `current/v6.2`.
