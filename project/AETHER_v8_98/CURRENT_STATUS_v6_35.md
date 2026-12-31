# AETHER v6.35 — nested UCT policy variance decomposition

Active v6 development line; package path remains `current/v6.2/`. This is a development diagnostic, not preregistered or confirmatory.

- 24 fixed latent worlds per depth/reward-model condition; four independent search streams per world/coefficient/candidate; depths 3/4; correlated Gaussian and uncorrelated Uniform; c in {0.5, sqrt(2), 2.0}.
- Added 4,608 candidate-level records and 1,152 world/replicate aggregates. Between-world and within-world variation are reported descriptively; pairwise extracted-policy disagreement is 0.255–0.495 across conditions.
- c=2.0 has the lowest mean regret in three of four development cells; sqrt(2) in uncorrelated Uniform depth 4. No parameter selected or changed.
- Four search replicates per world are insufficient for precise variance components; zero clipped between-world components do not imply zero true heterogeneity.
- Targeted tests: 26 passed; compileall passed. Full integrated suite NOT VERIFIED.
- G0 awaits independent review; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. No confirmatory seeds.
- Next: increase nested search replicates and use a predeclared hierarchical bootstrap over worlds/replicates; do not retune on v6.35 outcomes.

See `current/v6.2/CURRENT_STATUS_v6_35.md`, `current/v6.2/docs/UCT_Variance_Decomposition_v6_35.md`, and `current/v6.2/results/dev/uct_variance_decomposition_v6_35.json`.
