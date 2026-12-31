# AETHER v6.36 — hierarchical bootstrap audit

Active v6 development line; package path remains `current/v6.2/`. Development-only reanalysis of v6.35 nested UCT records; not a new experiment or confirmatory evidence.

- Implemented world-first, replicate-within-world bootstrap (2,000 draws, seed 636035), equal world weighting, 95% percentile intervals for mean regret, and paired-world coefficient contrasts.
- Added descriptive association between world-average regret and within-world replicate SD; this is not causal and is distinct from action disagreement.
- Correlated-Gaussian results show clearer separation between c=0.5 and higher tested coefficients, especially at depth 4; most Uniform contrasts overlap zero. No hyperparameter selected or changed.
- Dataset remains 24 worlds × 4 replicates; bootstrap cannot substitute for more independent clusters. Full integrated suite NOT VERIFIED.
- Targeted tests: 4 passed; compileall passed.
- G0 awaits independent review; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. No confirmatory seeds.
- Next: design a larger nested development experiment with predeclared world/replicate counts and power/precision rationale; keep all coefficients frozen until design review.

See `docs/UCT_Hierarchical_Bootstrap_Audit_v6_36.md` and `results/dev/uct_hierarchical_bootstrap_v6_36.json`.
