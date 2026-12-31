# AETHER current status — v9.24

Active development branch: `current/v6.2` (unchanged).

Latest increment: **v9.24 BMPS candidate Monte Carlo decision-stability audit**.

- Audited the v9.19 one-step expected-EVPI-reduction candidate across four fixed Beta posterior states, three computation costs, three total horizons, three MC sample sizes, and 24 independent decision seeds per cell (108 cells).
- Mean STOP frequency over 36 cells per MC sample size: 0.679 at 128 draws, 0.745 at 512, and 0.817 at 2048. These are descriptive finite-grid frequencies, not universal stability guarantees.
- Confirmed structurally and with regression test that for any positive remaining horizon, the candidate action is invariant to horizon magnitude given identical state/cost/MC seed. Remaining horizon only forces STOP at zero. Candidate is not horizon-adaptive.
- BMPS test family + v9.19 adapter + v9.24 tests: 136 passed, 1 existing scikit-learn GP convergence warning.
- No confirmatory seeds, confirmatory benchmark, superiority claim, or external-validity claim.
- General AETHER `R_comp` and `EVPI + R_comp` closure remain unapproved.

See `current/v6.2/publication/v9_24_bmps_decision_stability/` for audit, machine-readable result, gate, and manifest.
