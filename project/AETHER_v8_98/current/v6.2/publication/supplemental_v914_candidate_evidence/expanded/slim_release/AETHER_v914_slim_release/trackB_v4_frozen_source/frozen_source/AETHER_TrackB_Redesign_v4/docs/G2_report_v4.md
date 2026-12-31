# G2 report v4 — exact estimator calibration

**Decision: PASSED (exact small-instance calibration).**

## Exact reference

| Quantity | Exact value |
|---|---:|
| Bayes-adaptive finite-compute value, `V_BA` | 0.7402 |
| Perfect-information value, `V_PI` | 1.0000 |
| `EVPI = V_PI - V_BA` | 0.2598 |
| B1 value | 0.5000 |
| B1-relative `R_comp = V_BA - V_B1` | 0.2402 |
| Total B1 decision gap | 0.5000 |
| Decomposition closure error | 0.0000 |

## Monte Carlo calibration

The frozen runner used 100 independent replications with 2,048 episodes per replication. It estimated full-plan value, perfect-information value, B1 value, EVPI, computational regret and total regret. The worst metric was B1-relative computational regret.

| Metric | RMSE | Bootstrap upper 95% bound | Threshold |
|---|---:|---:|---:|
| `V_BA` | 0.01046 | 0.01155 | 0.025 |
| `EVPI` | 0.01046 | 0.01151 | 0.025 |
| `R_comp` | 0.01442 | 0.01594 | 0.025 |
| `R_total` | 0.01034 | 0.01139 | 0.025 |

Maximum absolute decomposition closure error was zero at the reported floating-point precision. All metrics met the frozen threshold.

## Scope

G2 is validated only for this exact two-diagnostic parity instance and the declared B1 reference policy. It does not certify large-instance reference-planner error or planner-specific `R_comp` for unrelated methods.
