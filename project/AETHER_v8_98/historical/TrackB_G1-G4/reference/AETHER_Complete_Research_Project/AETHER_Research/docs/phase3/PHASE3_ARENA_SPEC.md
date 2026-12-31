# TRIAGE P3 — Arena-N and baselines specification

## Purpose
P3 implements the master-plan T2 Arena-N main testbed and the B0–B7 planning
baselines. The separate uniform-model greedy action is used only for the
prediction-relevance diagnostic. The earlier T1 multi-step fixed-continuation
estimator study remains supporting estimator validation; it is not the official
P3 acceptance gate.

## Environment
- Boss actions: QuickAttack, HeavyAttack, AreaAttack, Dodge, Block, Reposition.
- Player actions: LightAttack, HeavyAttack, Dodge, Block, Retreat.
- State includes bounded boss/player HP (0–10), distance bucket (0–2),
  cooldown/wind-up counters, phase, tick and last actions.
- Player policies include aggressive, defensive, evasive, mixed stochastic,
  weighted random-legal, two non-Markov policies, two reactive policies,
  two strategy-shift schedules with seed-random shift times, and one held-out
  unseen policy. `random_legal` is weighted rather than exactly uniform because
  a truly uniform opponent cannot pass the oracle-vs-uniform prediction
  relevance test by construction.
- Player response depends on the boss action. This action-conditioned feedback
  is mandatory for information gathering to have value.
- ArenaN schedules independent duels asynchronously using action durations.
  A hard per-tick service limit triggers cached-plan/greedy legal fallback and
  records each deadline miss. The caller supplies the selected agent IDs in
  scheduler priority order, so a later global allocator can choose any ready
  subset rather than being forced to serve the lowest agent IDs.

## Baselines
- B0 root Monte Carlo tree search with a uniform-random opponent and uniform legal rollout policy.
- B1 posterior-predictive greedy.
- B2 exact finite-horizon expectimax over ArenaState transitions and
  contextual Dirichlet counts.
- B3 fixed-budget MCTS under the posterior-mean opponent model (low/medium/high budgets).
- B4 root sequential halving using shared posterior theta samples and common
  random numbers.
- B5 simple-regret/KG-only adaptive sampling.
- B6 entropy-threshold adaptive budget.
- B7 confidence-separation (LUCB-style) stopping heuristic.

## Important scope limitation
B2 is exact for the implemented finite-horizon ArenaState transition model
and contextual Dirichlet response model. The Arena-N environment is still a
finite abstraction, not a Unity game simulation. These limits must remain
explicit in any paper.

## Acceptance checks
`python -m triage.experiments.run_phase3_arena_validation` validates bounded
state, non-dominance of the payoff rows, and the prediction-relevance condition
against the uniform-model action for every policy in the implemented policy
library at the initial state. This is a rules-level oracle diagnostic, not a
full trajectory regret result.
