# AETHER v6.20 — current status

- Continued from v6.19 without modifying historical P0–P11, Track A, Track B v4/v5, or frozen evidence.
- Added `src/aether_v6/uct_mcts.py`: generic finite-horizon UCT over explicit finite-state MDPs, with persistent `(state, remaining_horizon)` nodes, UCB1, stochastic transition sampling, child expansion, random rollout closure and discounted return backup.
- Added `exact_finite_horizon_value` as a Bellman oracle for small finite MDPs.
- Targeted tests: 5 UCT tests passed in 0.86s. Combined UCT + VOC identity + VOC unit tests: 16 passed in 1.66s. Python compileall passed.
- Critical limitation: this is a generic finite-MDP UCT reference, NOT a canonical reproduction of Sezener & Dayan's continuous-observation Gaussian metareasoning UCT. It requires finite explicit transition distributions and hashable states. It is excluded from canonical G4 acceptance.
- The previous `hierarchical_ucb` remains a development-only heuristic, not canonical UCT.
- Full integrated suite was not run to completion in this increment; status remains NOT VERIFIED.
- G0 awaits independent review; G1 not passed; G2–G5 open/incomplete; G6 not frozen. No confirmatory seeds generated.
- Next: specify source-faithful Gaussian metareasoning state/transition semantics, validate posterior updates and rollout policy against exact small cases, then matched simulation/time budgets.
