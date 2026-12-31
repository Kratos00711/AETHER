# AETHER v9.26 — bounded horizon-aware BMPS lookahead

## Scope

This increment implements a truncated Bellman lookahead for the independent Beta–Bernoulli BMPS metalevel task. It searches at most a caller-selected number of computation decisions and uses the posterior-best-arm mean as the terminal value at the truncation boundary. The exact finite-horizon solver remains the small-state development oracle.

## Validation

- Depth 1 is checked against the exact one-computation reference.
- A depth at least as large as the remaining computation horizon is checked against the exact finite-horizon reference on small states.
- Requested depth is capped by the actual remaining horizon.
- State-cap and input validation fail closed.
- Focused tests: 15 passed.
- Full BMPS test family plus v9.19 adapter tests: 151 passed, 1 existing scikit-learn Gaussian-process convergence warning.

## Interpretation

This is a bounded approximation mechanism, not yet a demonstrated scalable or superior policy. When depth covers the full remaining horizon, it reduces to the exact dynamic program and therefore offers no computational advantage. Its useful operating regime is where depth is smaller than the remaining horizon; that regime requires explicit action-agreement, policy-value, runtime, and memory measurements against the exact oracle. No confirmatory seeds were generated.

## Gate

`DEVELOPMENT_IMPLEMENTED; APPROXIMATION_QUALITY_AND_RESOURCE_ADVANTAGE_NOT_YET_ESTABLISHED`.

The BMPS task-specific finite-horizon gap is not automatically the registered general AETHER `R_comp`, and no `EVPI + R_comp` closure is asserted. No superiority or external-validity claims are authorized.
