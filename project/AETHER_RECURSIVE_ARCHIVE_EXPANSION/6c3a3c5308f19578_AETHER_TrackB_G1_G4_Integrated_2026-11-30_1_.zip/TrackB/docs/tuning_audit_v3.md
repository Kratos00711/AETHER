# Tuning-effort audit — v3

Date: 30 November 2026. Status: preliminary, not a G4 pass.

- Posterior rollout candidate budgets tested: 16, 30, 32, 64 rollouts per decision in diagnostics.
- Expectimax candidate depths tested: 1, 2, 3.
- B1 has no tunable hyperparameters.
- The budget-30 rollout vs depth-2 expectimax comparison approximately matched transition counts (108,000 vs 107,040) on 120 evaluation roots.
- This is not a complete parity audit: configurations were not selected through a fully isolated tuning split followed by a locked evaluation split; full end-to-end wall-clock is not equal; required named baselines are absent.
- G1 result remains negative/inconclusive for the proposed planner. Do not pick a favourable candidate from these runs and call it confirmatory.
