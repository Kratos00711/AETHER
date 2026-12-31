# AETHER v9.25 — Horizon-aware BMPS reference-action audit

**Classification:** development-only diagnostic; not confirmatory evidence.  
**Active branch:** `current/v6.2`  
**Prior checkpoint:** v9.24 decision-stability audit.

## Objective

The v9.24 audit established that the v9.19 one-step expected-EVPI-reduction adapter does not use the magnitude of a positive remaining horizon when ranking actions. v9.25 makes the exact finite-horizon Bellman first action available as an explicit development oracle and compares the one-step candidate against it on a small, frozen posterior/cost/horizon grid.

## Semantic contract

`exact_meta_dp(alpha, beta, cost, horizon)` uses `horizon` total metalevel actions including a mandatory final STOP. Thus it allows at most `horizon - 1` computation actions. The recursion compares stopping at the current maximum posterior mean with each arm computation, subtracts the declared computation cost, and takes the posterior-predictive expectation over success/failure successor states. The v9.25 wrapper accepts `remaining` computation opportunities and calls the DP with `horizon = remaining + 1`.

For the independent Beta–Bernoulli model, the terminal reward is the latent mean of the arm selected by maximum posterior mean. The DP's STOP value is the maximum posterior mean, which is the conditional expectation of that terminal reward. Consequently the DP recurrence is a finite-horizon Bayes-adaptive optimum for this narrowly specified task, subject to the implementation's integer-count state restriction and exact-state resource envelope.

## Implementation

Added `src/aether_v6/bmps_horizon_aware_reference_v925.py`:

- `choose_horizon_aware_reference_action`: validated wrapper returning the exact Bellman-optimal first action, value, stop value, and state count.
- `audit_horizon_aware_agreement`: compares the v9.19 one-step EVPI candidate's action with the exact reference action over a fixed grid. The audit records per-cell agreement and whether the oracle action changes with horizon.
- Exact DP state cap fails closed; it does not silently approximate.

This is an oracle and audit interface, **not** a scalable new AETHER candidate. The v9.19 candidate remains unchanged and remains a one-step heuristic. The next development task is to design a computationally bounded horizon-aware approximation and evaluate its value/regret against this oracle where exact DP is tractable.

## Development-grid result

Frozen grid: four posterior states × three costs × five remaining-computation horizons = 60 cells; candidate Monte Carlo sample count 2,048. Results:

- Exact-oracle action agreement: **47/60 (78.33%)**.
- Oracle action changed across the tested horizons in **4/12** state-cost slices.
- For the symmetric Beta(1,1) two-arm prior, the oracle selected STOP with zero computation opportunities and COMPUTE_ARM_0 with one or more opportunities at all three tested costs.
- For the three-arm imbalanced state at cost 0.005, the oracle selected STOP at remaining horizons 0 and 1, then COMPUTE_ARM_0 from horizon 2 onward.

These are finite-grid diagnostics, not a population guarantee. Exact action ties use the existing DP's deterministic STOP/tie behavior and arm iteration order. The 78.33% action agreement is not policy-value equivalence and does not quantify a value gap.

## Validation

- Focused v9.23–v9.25 tests: **18 passed**.
- Full BMPS-related test family plus the v9.19 adapter tests: **143 passed, 1 warning**.
- The warning is an existing scikit-learn Gaussian-process noise-level convergence warning in the v6.16 protocol test.
- No confirmatory seeds were generated.

## Scientific interpretation and gates

1. The exact DP is a valid small-state finite-horizon oracle for the specified independent Beta–Bernoulli task; it is not a canonical implementation of all BMPS settings and does not establish broader benchmark fidelity.
2. The current one-step candidate disagrees with the oracle in 13/60 grid cells. The mismatch rate motivates a horizon-aware approximation but is not evidence of benchmark superiority or inferiority.
3. This task-specific Bellman gap is not automatically the registered general AETHER `R_comp`.
4. No `EVPI + R_comp` decomposition closure is asserted.
5. No external-validity, generalization, or superiority claim is supported.
6. No confirmatory comparison is authorized or performed.

**Gate:** `DEVELOPMENT_ORACLE_AVAILABLE; HORIZON_AWARE_CANDIDATE_NOT_IMPLEMENTED; CONFIRMATORY_NOT_AUTHORIZED`.
