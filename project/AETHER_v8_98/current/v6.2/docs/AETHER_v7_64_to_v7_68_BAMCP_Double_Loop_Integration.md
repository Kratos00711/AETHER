# AETHER v7.64–v7.68 — BAMCP Double-loop integration

**Active line:** `current/v6.2`  
**Classification:** development-only; no confirmatory execution, tuning campaign, or gate promotion.

## v7.64 — source-faithful deterministic Double-loop task

Implemented `src/aether_v6/bamcp_double_loop_v764.py` from Figure 9(a) in Guez, Silver & Dayan (2013), p. 867, cross-checked with Strens (1999), Figure 4.3 and its textual description:

- States 0–8; state 0 is the common start; actions `a` and `b`.
- Right loop: `0 --a--> 1 --> 2 --> 3 --> 4 --> 0`; intermediate states 1–4 advance under either action. State 4 gives reward 1 for either action.
- Left loop: `0 --b--> 5 --b--> 6 --b--> 7 --b--> 8 --> 0`; at states 5–7, action `a` returns to state 0. State 8 gives reward 2 for either action.
- All other state-action rewards are zero. This is implemented as known `R(s,a)`, consistent with the paper's MDP definition `R:S×A→R` and the edge labels in Figure 9(a).
- Source settings: discount 0.95; 1,000 real environment steps.
- Independent transition prior: one Dirichlet row for every state-action pair, each of the 9 successor components alpha=1/9 (total concentration 1).

The module provides deterministic environment dynamics, prior/posterior parameters, collapsed predictive probabilities, and a lazy root-sampled transition model. A sampled row is cached for one simulation and a fresh model object is used for each new simulation.

## v7.65 — independent prior validation

`experiments/validate_bamcp_double_loop_v765.py` checks prior sampler row means and variances against analytic Dirichlet moments. The fixed-seed 50,000-draw development diagnostic is saved at `results/dev/bamcp_double_loop_prior_validation_v765.json`. Maximum absolute component-mean error: 0.001047; maximum absolute component-variance error: 0.000538. This validates the row sampler only, not the planner or paper benchmark.

## v7.66 — BAMCP search integration

Added `src/aether_v6/bamcp_double_loop_planner_v766.py`, a separate domain-specific development planner implementing the structure of Algorithm 1:

- One posterior model sample per simulation.
- Lazy transition-row sampling, fixed within each sampled simulation model.
- History-indexed UCT with exploration constant c=3.
- Model-free Q-learning rollout values updated only from real observed transitions.
- Epsilon-greedy rollout policy with epsilon=0.5.
- A required explicit rollout learning rate, because the inspected paper does not report a fully specified value for this engineering detail.

This is a Python implementation of the described algorithmic structure, not author C++ source parity. The per-call bounded search-depth option is a development control, not a paper result.

## v7.67 — bounded 1,000-step integration smoke

Added `experiments/run_bamcp_double_loop_development_v767.py`. It runs the true deterministic 9-state environment for 1,000 real steps with 10 simulations per decision and a depth cap of 32, using c=3, epsilon=0.5, gamma=0.95 and an explicitly AETHER-selected Q-learning rate of 0.1. The result is stored in `results/dev/bamcp_double_loop_development_v767.json`.

Observed single-trajectory total undiscounted reward: 250. Mean local planning time: 1.47 ms; p95: 1.83 ms; max: 46.12 ms. These are machine-local diagnostics only. This is not an expected-return estimate, not the paper's 10–10,000 simulation/time-cap sweep, and not a reproduction of the reported BAMCP mean return.

## v7.68 — independent source mapping and arithmetic audit

Added `tools/audit_bamcp_double_loop_v768.py` and `diagnostics/BAMCP_DOUBLE_LOOP_SOURCE_MAPPING_AUDIT_v768.json`. A separately literalized transition matrix checks all 18 state-action rows. Additional checks cover the symmetric prior, successor-independent known `R(s,a)`, fixed-policy 1,000-step returns (right 200; left 400), and discounted geometric-series values. All five checks pass.

## Source facts versus implementation details

| Item | Source-supported | AETHER operationalization |
|---|---|---|
| True domain | 9 states, 2 actions, deterministic; two five-step loops | State numbering and transition table transcribed from Figure 9(a) |
| Rewards | Right loop returns 1; left loop returns 2 | Known R(s,a): state 4 gives 1, state 8 gives 2 |
| Prior | Symmetric Dirichlet alpha=1/|S| | Independent rows with alpha=1/9 each component |
| BAMCP | Root sampling, lazy sampling and rollout learning | Python history-tree UCT and per-simulation lazy row cache |
| UCT | c=3 | c=3 |
| Rollout | epsilon-greedy, epsilon=0.5 | epsilon=0.5; Q-learning alpha=0.1 explicitly AETHER-selected |
| Benchmark | 1,000 steps; planning cap 0.25 s/step; simulation range 10–10,000 | Low-compute smoke with 10 simulations and depth 32; no timing-cap claim |

## Remaining BAMCP Double-loop reproduction gaps

- Verify all implementation details against the authors' C++ source repository.
- Reproduce the planning-time/number-of-simulations sweep under 0.25 s per real decision.
- Confirm rollout Q-learning update schedule/learning rate and reward/prior handling against author code.
- Run multiple independent task/world seeds and reproduce the reported mean undiscounted return 387.6 ± 1.5; do not infer this from a single smoke trajectory.
- Compare against applicable SBOSS, BEB and BFS3 implementations with their source parameter grids and timing parity.
- Complete independent human review before any G0 or independent-signoff component of G4 can pass.

Grid5, Grid10, Dearden's Maze, G0–G6 statuses and the other comparator families remain open. No confirmatory manifests or runs were created.
