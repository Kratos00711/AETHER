# AETHER Phase 2 measured diagnostics

- Python: `3.13.5`
- NumPy: `2.3.5`
- Seed: `20261127`
- EVPI reference: 200,000 posterior model draws (numerical, not analytic).

## EVPI estimator comparison

| Estimator | Estimate |
|---|---:|
| Plug-in | 0.00000000 |
| Nested Monte Carlo reference | 0.34872505 |
| Two-half replication | 0.34872505 |

The plug-in estimate is zero in this benchmark because replacing the uncertain opponent model with its posterior mean removes the variation that EVPI measures. The nested estimate is a finite-sample Monte Carlo reference, not an exact integral.

### Repeated-sample estimator diagnostics (100 independent runs, 2,048 models/run)

| Estimator | Mean | Bias vs. large-sample reference | RMSE | SD |
|---|---:|---:|---:|---:|
| Plug-in | 0.000000 | -0.348725 | 0.348725 | 0.000000 |
| Nested Monte Carlo | 0.349428 | 0.000703 | 0.005994 | 0.005982 |
| Two-half replication | 0.349428 | 0.000703 | 0.005994 | 0.005982 |

## Posterior-predictive computational regret

This grid uses a near-symmetric Dirichlet prior (1.1,1,1), because the symmetric default prior with cyclic payoff creates a three-way root tie and therefore cannot reveal root-action selection regret. Each cell is 30 independent finite-estimator runs. The planner selects one root action from rollout estimates averaged across posterior models; regret is evaluated against exact posterior-predictive action values. This is R_comp, not regret against a clairvoyant who knows each sampled theta.

| Posterior models | Rollouts/model/action | Repeats | Mean R_comp | SD | Selection error rate | Mean abs. Qbar error | Mean off-diagonal covariance |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 256 | 8 | 30 | 0.011828 | 0.019837 | 0.3000 | 0.023960 | -0.104078 |
| 256 | 32 | 30 | 0.008602 | 0.016801 | 0.2333 | 0.021516 | -0.103525 |
| 256 | 128 | 30 | 0.005376 | 0.012227 | 0.1667 | 0.019129 | -0.103329 |
| 1024 | 8 | 30 | 0.001075 | 0.005889 | 0.0333 | 0.011689 | -0.102411 |
| 1024 | 32 | 30 | 0.002151 | 0.008184 | 0.0667 | 0.010964 | -0.103738 |
| 1024 | 128 | 30 | 0.001075 | 0.005889 | 0.0333 | 0.010476 | -0.102744 |

## Interpretation and limits

1. Conditional action values are computed exactly for each sampled opponent model.
2. Root-action computational regret is `max_a Qbar_a - Qbar_argmax(Qbar_hat)`, evaluated against exact posterior-predictive values. It excludes EVPI and is not regret against a clairvoyant who knows theta.
3. Common random numbers pair action outcomes within each model/replicate. The full 3x3 covariance matrix is retained per model.
4. Posterior model uncertainty and finite-rollout noise are represented separately: theta is sampled first; rollout outcomes are then sampled conditional on theta.
5. This is a one-step fixed-continuation estimator benchmark. It is not the multi-step Phase-1 Bayes-optimal episode policy, and it does not validate PROBE or the full CRR controller.
6. The split-sample field is a two-half replication diagnostic. Because conditional Q and the posterior-mean baseline are analytic here, averaging the two half estimates is algebraically identical to the pooled nested-MC estimate; it is not an independent bias correction.
7. EVPI's numerical reference is based on 200,000 posterior draws. Exact posterior integration of the maximum of the three action values is not yet implemented.

Machine-readable results: `PHASE2_RESULTS.json`.
