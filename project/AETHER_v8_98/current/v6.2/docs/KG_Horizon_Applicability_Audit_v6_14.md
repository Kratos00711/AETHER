# KG horizon applicability audit — v6.14

Date: 2026-12-01

## Scope

This increment audits what the current `kg_values` comparator actually computes and where it is valid. It does not claim a new KG algorithm or close G4.

## Canonical role

The Knowledge Gradient policy selects the next measurement by maximizing the expected one-step increase in terminal decision value. In the independent Beta-Bernoulli specialization, after sampling arm `i`, the predictive outcomes are Bernoulli with probability `alpha_i/(alpha_i+beta_i)`. The posterior mean of the sampled arm changes to `(alpha_i+1)/(alpha_i+beta_i+1)` after success and `alpha_i/(alpha_i+beta_i+1)` after failure. Other arms' means remain unchanged. `kg_values` exactly enumerates these two outcomes and computes the expected increase in the maximum posterior mean.

This is a one-step lookahead index. Recomputing it after each observation yields a receding-horizon myopic policy; it is not equivalent in general to solving the full finite-horizon Bayesian dynamic program.

## Independent finite-horizon counterexample

For `alpha=[1,1,2]`, `beta=[2,3,3]`, the one-step KG values are `[1/30, 0, 0]`, so KG uniquely selects arm 0. An independent exact dynamic program with two observations remaining and terminal utility `max_i E[theta_i | data]` gives first-action values approximately `[0.4333333333, 0.435, 0.4333333333]`, so the two-step optimal policy selects arm 1. This is not a defect in canonical myopic KG; it demonstrates why the baseline must be labeled and compared in its proper one-step role, not described as an exact multi-step planner.

## Implementation hardening

`kg_values` now rejects empty, non-1D, mismatched, non-finite, zero, or negative Beta parameter vectors. The one-step predictive calculation itself is unchanged.

## Validation

- Existing exhaustive one-step Bernoulli reference and arm-permutation tests retained.
- New exact two-step DP counterexample test added.
- New invalid-input and permutation/nonnegativity tests added.
- Targeted KG tests: 11 passed.
- `compileall` passed.

## Limitations and gate impact

This validates the one-step Beta-Bernoulli specialization and clarifies horizon applicability. It does not reproduce all variants of KG in the literature (e.g., Gaussian or correlated-belief formulations), establish performance superiority, or establish matched-budget policy fidelity. G4 remains OPEN. No confirmatory seeds or experiments were generated.

## References

- Frazier, Powell & Dayanik (2008), “A Knowledge-Gradient Policy for Sequential Information Collection,” *SIAM Journal on Control and Optimization*, 47(5), 2410–2439, DOI: 10.1137/070693424.
- Ryzhov, Powell & Frazier (2008), “The Knowledge Gradient Algorithm for Online Learning.”
