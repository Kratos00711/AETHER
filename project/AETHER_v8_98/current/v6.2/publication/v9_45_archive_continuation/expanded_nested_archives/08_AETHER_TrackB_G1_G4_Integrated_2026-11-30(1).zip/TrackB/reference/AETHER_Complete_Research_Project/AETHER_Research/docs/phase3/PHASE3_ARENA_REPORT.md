# TRIAGE P3 — Arena-N implementation and validation report

## Implemented scope
This phase adds the Arena-N finite-state duel abstraction, six boss actions,
five player actions, contextual opponent policies, action-conditioned response
feedback, asynchronous ArenaN scheduling, hard per-tick service limit, cached
plan/greedy legal fallback, and B0–B7 baselines. B0 and B3 are root MCTS variants with uniform and
posterior-mean opponent models respectively; B2 performs finite-horizon
expectimax over ArenaState and contextual Dirichlet counts. B4 uses shared
posterior theta samples and common random numbers for root sequential halving.

## Arena-N reward matrix

All values are boss-perspective immediate reward. Columns are player actions
LightAttack, HeavyAttack, Dodge, Block, Retreat; rows are boss actions.

| Boss action | LightAttack | HeavyAttack | Dodge | Block | Retreat |
|---|---:|---:|---:|---:|---:|
| QuickAttack | 2 | 1 | -1.5 | -1 | -2 |
| HeavyAttack | 4 | 3 | -3 | 0 | -2 |
| AreaAttack | 1 | 2 | 1.5 | -2 | 0 |
| Dodge | -1 | -2 | 3 | 1 | 2 |
| Block | -2 | -1 | 0 | 3 | 1 |
| Reposition | 0 | -1 | 1 | 0 | 3 |

The `random_legal` policy is weighted-random over legal player actions rather
than exactly uniform. This preserves a distinct random policy while allowing
the required oracle-versus-uniform-model prediction-relevance diagnostic to
remain identifiable; an exactly uniform opponent would, by definition, offer
no prediction advantage over the uniform model for that policy. Strategy
shift policies sample a deterministic, seed-reproducible shift time in [3, 8].

## Rules-level validation
The reproducible script is `src/triage/experiments/run_phase3_arena_validation.py`.
It checks that no boss action row componentwise dominates another and computes
the exact one-step value gap between the oracle-model action and the
uniform-model greedy reference action for each of the 12 implemented player policies at the
initial state.

- Dominance pairs: **0**
- Policy library size: **12**
- Minimum oracle-over-uniform value margin: **0.20**
- Mean margin across policies: **1.6560**
- Positive margins across all listed policies: **12/12**

These are deterministic expected-value diagnostics from the specified payoff
table and policy library, not Monte-Carlo trajectory results or full-match
regret. The held-out policy is included as a policy-level generalisation
diagnostic, but no train/dev/test policy split has yet been frozen.

## Broader prediction-relevance follow-up
The initial-state result is supplemented by a state-conditional and paired
trajectory development experiment. See
`PHASE3_BROADER_RELEVANCE_REPORT.md` for the 96 policy-state cells, 360 paired
episodes, tie cells, policy-regime breakdown, and same-context prediction
scores. The exact policy oracle outperforms the uniform-model reference on all
86 cells where their selected actions differ; 10 other cells are ties.

## Remaining P3 limitations
- The environment is an intentionally compact research abstraction, not a
  production game or Unity implementation.
- The broader experiment uses the exact synthetic policy definition as an
  oracle; it does not show that a learned posterior predictor generalises to
  unseen real opponents.
- Opponent policy library and payoff values require independent review before
  preregistration, and a policy/session train-dev-test split remains to be
  frozen.
- B8/B9 are intentionally deferred to P6/optional work per the master plan.

## Reproduction
Run `python -m triage.experiments.run_phase3_arena_validation` after installing
the package. Machine-readable output: `results/phase3_arena/P3_ARENA_VALIDATION.json`.
