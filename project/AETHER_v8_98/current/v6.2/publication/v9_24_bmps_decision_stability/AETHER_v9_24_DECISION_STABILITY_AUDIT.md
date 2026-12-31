# AETHER v9.24 — BMPS candidate Monte Carlo decision-stability audit

## Scope
This increment audits numerical decision variability in the v9.19 one-step expected-EVPI-reduction candidate. It does not alter the policy, tune its threshold, generate confirmatory seeds, or claim general AETHER validity.

## Design
- Four fixed public Beta posterior states: symmetric two-arm prior, clear-leader two-arm state, close-posterior two-arm state, and a three-arm mixed state.
- Computation costs: 0.005, 0.01, 0.02.
- Total metalevel horizons: 1, 2, 5 (the adapter receives remaining computation opportunities, so horizon 1 is STOP-only).
- Independent decision Monte Carlo seeds: 24 replicates per cell.
- EVPI Monte Carlo sample sizes: 128, 512, 2048.
- 108 state/cost/horizon/sample-size cells.

## Results
The descriptive mean STOP frequency across the 36 cells at each sample size was:

| EVPI draws per decision | Mean STOP frequency | Mean compute-any frequency | Cells with STOP frequency strictly between 0.1 and 0.9 |
|---:|---:|---:|---:|
| 128 | 0.679 | 0.321 | 14/36 |
| 512 | 0.745 | 0.255 | 10/36 |
| 2048 | 0.817 | 0.183 | 3/36 |

These are averages over a deliberately small, finite grid and 24 decision seeds per cell. They are descriptive, not calibrated error probabilities or population-wide stability guarantees. Increasing Monte Carlo precision generally reduced ambiguous STOP/COMPUTE frequencies in this grid, but this trend must not be generalized beyond the tested states and costs. Symmetric-arm states can also split compute selections across exchangeable arms; arm-label frequency is not itself evidence of instability.

## Structural finding: horizon dependence
For every positive remaining horizon, the adapter's decision calculation is identical when posterior, cost, Monte Carlo sample count, and seed are held fixed. The `remaining` argument only forces STOP at zero; it does not change action values or continuation value when it is positive. A regression test now verifies this. Therefore the candidate is not horizon-adaptive despite receiving the remaining-horizon input. This is a substantive limitation for finite-horizon metalevel control.

## Interpretation
1. Finite-Monte-Carlo action noise is material near the candidate's ratio threshold and for some tested posterior/cost cells.
2. Higher draw counts improved empirical decision concentration in this finite audit, but no universal sample-size guarantee is established.
3. The policy's action ranking is structurally invariant across all positive remaining horizons; it is a one-step heuristic, not a finite-horizon Bellman policy.
4. No posterior-state uncertainty, action-value confidence interval, sequential stopping rule, or decision-stability threshold is yet part of the candidate.
5. This audit does not establish a general AETHER `R_comp`, `EVPI + R_comp` closure, BMPS superiority, or external validity.

## Gate
- Monte Carlo decision variability: **characterized descriptively; not certified stable**.
- Horizon-aware continuation: **not implemented**.
- General AETHER semantic mapping and decomposition: **still open**.
- Confirmatory authorization: **not granted**; no confirmatory seeds generated.

**Decision:** `DEVELOPMENT_AUDIT_ONLY__CANDIDATE_REMAINS_ONE_STEP_AND_NOT_HORIZON_ADAPTIVE`.
