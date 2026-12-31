# IDS / V-IDS extreme-posterior and arm-scaling audit — v6.9

## Scope

This increment stress-tests the independent Beta-integral reference and the Monte Carlo (MC) posterior statistics used by IDS/V-IDS. It does not close G4 or establish policy-level canonical fidelity.

## Numerical-reference hardening

The v6.8 adaptive `scipy.integrate.quad` implementation could emit `IntegrationWarning` while still returning finite values. The reference now captures QUADPACK `IntegrationWarning` and raises `ArithmeticError` rather than allowing an unresolved integral to be treated as validated. Non-finite estimates/errors are also rejected.

This is a conservative failure policy, not a fix to the underlying difficult integral. The reference remains unsuitable for some highly singular Beta shapes until a more robust independent integration strategy is implemented.

## Extreme-shape stress results

| Posterior configuration | Result |
|---|---|
| Beta shapes [0.05, 0.08] / [0.07, 0.06] | Rejected: QUADPACK roundoff / convergence warning |
| Three-arm very-small-shape case | Rejected: QUADPACK roundoff / convergence warning |
| Concentrated shapes around 500 | Reference returned without warning |
| Near-boundary, highly concentrated four-arm case | Reference returned without warning |

The first two are explicit limitations, not passes. The experiment JSON records outcomes and messages.

## Arm-count / MC scaling

Compared independent MC estimates with quadrature for 2, 3, 4, 5 and 8 arms. Each state used 3 independent repetitions at 20,000, 100,000 and 200,000 posterior draws. Across all runs, the largest observed absolute discrepancies were:

| Quantity | Maximum observed absolute discrepancy |
|---|---:|
| Expected regret (`delta`) | 0.0049944 |
| Mutual information | 0.0021083 |
| Variance information | 0.0009970 |
| Optimal-arm probability (`pstar`) | 0.0070459 |

These maxima include the smallest 20,000-draw condition and are not confidence bounds. The eight-arm test independently verifies that the quadrature probabilities normalize and that a 200,000-draw MC estimate agrees within a predeclared 0.006 absolute tolerance for the selected state.

## Tests and artifacts

- Strict unresolved-quadrature rejection test.
- Eight-arm quadrature/MC comparison test.
- Experiment: `experiments/ids_extreme_scaling_v69.py`.
- Machine-readable results: `results/dev/ids_extreme_scaling_v6_9.json`.
- Full package suite and compile check: **112 passed**.

## Interpretation

The evidence supports the current MC implementation on the tested moderate-shape grid up to eight arms. MC error increases at smaller sample sizes as expected. The independent reference is not yet robust to all sub-unit Beta shapes; it now fails visibly rather than silently returning potentially unreliable values. No universal error guarantee is claimed.

## Gate status

G4 remains OPEN. The IDS/V-IDS statistic and optimizer checks are components of baseline validation only. Canonical policy replication, tuning parity, matched information/computation budgets, and wall-clock comparisons remain incomplete. No confirmatory seeds are authorized.

## Next work

Develop and cross-check an endpoint-robust quadrature strategy for Beta shapes below one (for example, a logit-domain or endpoint-weighted integration scheme) against an independent high-precision implementation. Do not loosen tolerances merely to make difficult cases pass.
