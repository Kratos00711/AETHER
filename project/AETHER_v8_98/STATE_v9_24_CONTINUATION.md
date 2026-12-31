# AETHER continuation state — v9.24

Resume from the complete v9.24 master archive. Keep `current/v6.2` active and preserve all historical/frozen evidence.

## Latest completed increment
v9.24: Monte Carlo decision-stability audit of the v9.19 one-step EVPI-reduction candidate.

## Verified results
- 108 fixed posterior/cost/horizon/MC-size cells; 24 independent decision seeds per cell.
- Mean STOP frequencies across cells: 0.679 (128 draws), 0.745 (512), 0.817 (2048).
- Positive-horizon structural invariance confirmed: the candidate's action is independent of remaining-horizon magnitude for fixed posterior/cost/MC seed. It only STOPs when remaining horizon is zero.
- 136 BMPS/adapter/stability tests passed; one existing sklearn GP convergence warning.
- No confirmatory seeds or superiority claims.

## Next recommended work
1. Decide whether to replace the one-step candidate with a genuinely horizon-aware metalevel policy using the exact finite-horizon Bellman value as a development oracle on tiny states.
2. Separate MC numerical error from policy approximation error; use paired common random numbers or independent replicated decision estimates with a predeclared precision/stability criterion.
3. Keep the task-specific finite-horizon gap separate from registered general AETHER `R_comp` until semantic alignment and decomposition closure are proven.
4. Do not launch confirmatory seeds without a frozen protocol and explicit authorization.
