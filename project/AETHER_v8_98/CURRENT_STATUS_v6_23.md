# AETHER v6.23 — current continuation state

Active working package: `current/v6.2/`.

Latest increment adds a restricted deterministic partial-search-tree reference implementing Sezener & Dayan (UAI 2020) Section 3 static/dynamic value semantics over correlated Gaussian leaf state-action values. The two-room/boxes Jensen counterexample, one-computation Proposition 1 sandwich, correlated posterior update, and validation checks pass (4 targeted tests). Combined targeted Gaussian/PST/UCT regression tests pass 23/23; Python compileall passes.

This is not a full canonical VOC-greedy MCTS reproduction. The stochastic bandit-tree transitions, VOC(phi) candidate selection, UCT-as-leaf-sampler, paper hyperparameter grid, and benchmark reproduction remain outstanding. Full integrated suite NOT VERIFIED. G4 remains OPEN / NOT PASSED. G0 open; G1 not passed; G2/G3/G5 open; G6 not frozen. No confirmatory seeds generated. Historical evidence unchanged.

Read `current/v6.2/CURRENT_STATUS_v6_23.md` and `current/v6.2/docs/PST_Value_Semantics_Reference_v6_23.md` for implementation details and next tasks.
