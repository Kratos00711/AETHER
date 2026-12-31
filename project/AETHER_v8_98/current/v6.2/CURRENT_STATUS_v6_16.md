# AETHER v6.16 — current status

- Added a staged BMPS multi-option protocol runner with disjoint training, shortlist-selection, and held-out test episode partitions.
- Defaults encode Callaway et al. (UAI 2018) reported budgets: 10 BO iterations, 1,000 training episodes per iteration, five shortlisted policies, 5,000 selection episodes per shortlisted policy, and 2,000 independent test episodes.
- The runner labels results `development_replication_not_confirmatory`; reduced budgets are explicitly smoke/pilot only.
- Added SeedSequence domain separation in BMPS episodes for latent-world draws, object-level outcomes, and feature Monte Carlo; added seed/arm/cost/sample validation.
- Targeted BMPS suite: **19 passed in 0.94s** (one non-fatal scikit-learn GP kernel convergence warning in a tiny test).
- Reduced actual orchestration smoke test completed with disjoint train/selection/test seed partitions; its 7-episode test score is not a performance claim.
- Full package suite was attempted for 300 seconds and timed out at approximately 52% progress. Full-suite status: **NOT VERIFIED**.
- `docs/BMPS_Paper_Protocol_Audit_v6_16.md` documents exact paper-reported budgets and remaining fidelity caveats. Full paper grid, optimizer source equivalence, exact-DP/blinkered comparisons, compute overhead, and paired inference remain outstanding.
- G0 awaiting independent review; G1 not passed; G2–G5 open/incomplete; G6 not frozen. G4 remains OPEN / NOT PASSED. No confirmatory seeds generated.
- Resume from this file, `docs/BMPS_Paper_Protocol_Audit_v6_16.md`, `STATE.md`, and `governance/GATE_LEDGER.md`.
