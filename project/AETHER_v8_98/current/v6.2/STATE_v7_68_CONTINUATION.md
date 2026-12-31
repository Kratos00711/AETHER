# AETHER v7.68 Continuation State

- Active branch remains `current/v6.2`; continue from v7.68, not an older checkpoint.
- Read first: `CURRENT_STATUS_v7_68.md`, `docs/AETHER_v7_64_to_v7_68_BAMCP_Double_Loop_Integration.md`, and `diagnostics/BAMCP_DOUBLE_LOOP_SOURCE_MAPPING_AUDIT_v768.json`.
- Source domain: `src/aether_v6/bamcp_double_loop_v764.py`.
- BAMCP adapter: `src/aether_v6/bamcp_double_loop_planner_v766.py`.
- Prior diagnostic: `results/dev/bamcp_double_loop_prior_validation_v765.json`.
- End-to-end 1,000-step smoke: `results/dev/bamcp_double_loop_development_v767.json`.
- 28 new focused tests passed; 63 broader BAMCP/canonical/KG tests passed; 830 tests collect; full suite not verified.
- Important: source rewards are known R(s,a): reward 1 at state 4 and reward 2 at state 8, for either action. Prior is independent symmetric Dirichlet per state-action row, alpha=1/9 per successor.
- Planner settings: root sample per simulation, lazy row cache, UCT c=3, rollout epsilon=.5. Q-learning alpha=.1 is AETHER-only because exact source setting has not been confirmed. Dev smoke uses 10 simulations/decision and depth cap 32; not source timing sweep or paper result reproduction.
- Next: inspect/obtain author C++ code for reward, rollout-learning and sampler parity; reproduce Double-loop planning-time sweep and multiple-run return; then Grid5/Grid10 sparse Dirichlet and Dearden Maze.
- G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
- No confirmatory seeds, confirmatory experiments, tuning campaign, gate promotions or paper drafting. Preserve P0–P11, Track A and frozen Track B v4.
