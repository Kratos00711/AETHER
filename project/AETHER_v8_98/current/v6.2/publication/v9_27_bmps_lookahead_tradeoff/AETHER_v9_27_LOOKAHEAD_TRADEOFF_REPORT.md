# AETHER v9.27 — bounded BMPS lookahead trade-off audit

## Scope
Development-only evaluation of the v9.26 bounded-depth Bellman lookahead against the exact finite-horizon `exact_meta_dp` oracle on the independent Beta–Bernoulli metalevel task. No confirmatory seeds were generated.

## Design
- 5 fixed posterior states (2- and 3-arm)
- computation costs: 0.005, 0.02, 0.05
- remaining computation horizons: 2, 3, 4, 5, 6
- lookahead depths: 1, 2, 3
- 75 state-cost-horizon cells per depth; 225 total candidate cells
- Candidate policy value calculated by exact recursive expectation under the deterministic bounded-lookahead policy, not by noisy rollout.

## Results
| Depth | First-action agreement | Mean exact policy-value gap | Maximum gap | Median candidate decision time | Median exact-oracle decision time | Median candidate/oracle expanded states |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 70/75 (93.33%) | 0.002434 | 0.029472 | 0.0467 ms | 0.2459 ms | 6 / 126 |
| 2 | 75/75 (100%) | 0.000052 | 0.001667 | 0.0633 ms | 0.2459 ms | 27 / 126 |
| 3 | 75/75 (100%) | 0.000000 | 0.000000 | 0.1317 ms | 0.2459 ms | 34 / 126 |

The exact policy-value gap is `V_exact - V_policy` for the same finite-horizon task and reward/cost convention. It is nonnegative in the evaluated grid. Depth 3 matches the exact policy value on this finite grid; this does not establish equivalence outside it.

## Interpretation and limitations
- Depth 2 is the strongest observed approximation trade-off in this grid: full first-action agreement, very small maximum policy-value gap, and fewer expanded states than the exact oracle.
- Depth 3 also matches the oracle on this grid but requires more states and runtime than depth 2; there is no demonstrated advantage to choosing it here.
- Depth 1 is cheaper but has five first-action disagreements and a larger policy-value gap.
- Timings are single-process local measurements and are sensitive to runtime noise; they are not cross-machine or production performance claims.
- Expanded-state counts are algorithmic work proxies, not measured RSS or total resource accounting.
- The finite grid is exploratory, not a preregistered confirmatory sample.
- This BMPS-task-specific policy gap is not automatically the project's general registered `R_comp`; no general `EVPI + R_comp` closure is claimed.
- No superiority claim versus canonical BMPS, Dynamic VOC, or other published methods is supported.

## Validation
- Focused tests: 57 passed.
- Full BMPS test family plus adapter: 157 passed, 1 existing scikit-learn Gaussian-process convergence warning.

## Gate
`STAGE_1_BMPS_CANDIDATE_DEVELOPMENT_GRID_COMPLETE; FORMAL_STAGE_SIGNOFF_REQUIRES_REVIEW`.
The depth-2 policy is the recommended development candidate for protocol design. Stage 1 does not authorize confirmatory evaluation; freeze Stage 2 protocol before any confirmatory run.
