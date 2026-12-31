# AETHER Phase 3 measured diagnostics

- Python: `3.13.5`
- NumPy: `2.3.5`
- Posterior models per cell: 64
- Continuation: posterior-predictive greedy after the forced root action
- Exact conditional Q: exhaustive response-branch expectation
- Posterior integration: finite Monte Carlo, not an analytic integral

| Horizon | Rollouts/model/action | Mean abs Q error | Conditional rollout regret | Selection error rate | Mean off-diagonal covariance |
|---:|---:|---:|---:|---:|---:|
| 2 | 16 | 0.181543 | 0.010953 | 0.1250 | 0.221897 |
| 2 | 64 | 0.095974 | 0.000000 | 0.1562 | 0.134760 |
| 2 | 256 | 0.052835 | 0.000000 | 0.0938 | 0.182356 |
| 3 | 16 | 0.230991 | 0.000000 | 0.1719 | 0.386697 |
| 3 | 64 | 0.121365 | 0.000000 | 0.1094 | 0.525720 |
| 3 | 256 | 0.059201 | 0.000000 | 0.0781 | 0.457647 |

The regret is evaluated using exact conditional Q averaged over the same finite posterior-model sample. It isolates trajectory Monte Carlo error from posterior integration error. The finite posterior-model sample itself is not an exact posterior integral.

These are fixed-policy estimator diagnostics, not Bayes-optimal episode regret and not evidence that AETHER's eventual controller improves performance.
