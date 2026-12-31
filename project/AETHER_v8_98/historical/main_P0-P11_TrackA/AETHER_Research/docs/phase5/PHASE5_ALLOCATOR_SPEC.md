# AETHER P5 — Global shared-budget allocator

## Purpose and plan alignment

P5 implements Section 4.6 and the P5 row of Section 10 in
`source/TRIAGE_Master_Plan_v1.md`. The repository/project is AETHER; TRIAGE is
the decision framework being studied.

The allocator reuses the P4 action-specific knowledge-gradient (KG) index,
discounted by the P4 compute-reducible-regret share (CRR). It does not create a
new allocation score. Internal simulation batches update per-agent rollout
estimates and sample counts, not the real posterior model.

## Scheduling contract

1. Each request identifies a unique agent, its current P4 posterior model,
   legal actions, urgency, deadline and optional cached action.
2. Each agent receives its configured minimum number of batches in descending
   urgency, then ascending deadline, then ascending stable agent ID.
3. If the tick budget cannot cover every minimum batch, remaining agents use
   a legal cached action where possible, otherwise posterior-predictive greedy.
   Every such fallback is explicitly logged as a deadline miss.
4. Remaining batches are dispatched by a max-heap over the CRR-discounted P4
   THINK index. After each batch, the selected agent's rollout estimates,
   counts and index are updated and the agent is reinserted.
5. In `budget_constrained` mode every available full batch is spent, including
   when a Monte-Carlo KG estimate is zero. The index still determines priority;
   it does not cause unused hard-budget capacity. In `cost_penalised` mode the
   allocator stops when the discounted index does not exceed `lambda_c`.
6. The hard budget is enforced in indivisible batches. No partial batch starts.
7. Every agent returns an ACT action. PROBE is intentionally deferred to P6;
   P5 does not pretend that the PROBE stage exists.

## Baselines

- `equal_split`: static equal batch share, with remainder assigned by priority.
- `entropy_proportional`: integer batch shares proportional to predictive
  entropy using deterministic largest-remainder apportionment.
- `per_agent_adaptive_equal_share`: equal budget share per agent, with local
  P4 THINK/VOC selecting within that share. It uses the same decomposition
  sample count, rollout count and KG Monte-Carlo sample count as the global
  allocator. In the controlled budget-constrained experiment it consumes the
  exact assigned share so actual simulations match.
- `round_robin`: batch-by-batch cyclic service with a deterministic seed-based
  starting position.

The equal-simulation comparison requires every method to consume exactly the
same total simulations per decision epoch. A run fails loudly if any method
uses fewer or more than its configured budget. The older P5 pilot, which allowed
some methods to stop early, is retained as a historical pilot and is superseded
by the controlled-budget study.

## Sustained development experiment

`src/triage/experiments/run_phase5_allocator_validation.py` runs the Arena-N
development study over N = 4, 16, 64, 256, with at least 30 paired development
seeds per N and 30 decision epochs per run. Each decision epoch has the same
hard simulation budget for all methods. When a duel terminates, a new duel is
started with a deterministic episode seed while the agent's learned posterior
is retained. This P5 workload wrapper exercises repeated allocation decisions
without changing the Arena-N transition rules or posterior-update contract.

Seeds use a hierarchical NumPy `SeedSequence.spawn` tree for experiment,
N regime, scenario, agent/episode and decision-epoch allocator streams. The
same scenario/agent/epoch streams are recreated for each method to preserve
paired scenarios; the generated development seed list and source SHA-256
hashes are recorded with the results. Test-seed streams are not generated.

Methods are paired by scenario seed. Metrics include decision regret against
the known-policy one-step oracle, exact simulation counts, deadline misses,
Jain simulation-allocation fairness, reward, active decisions, episode resets,
and wall-clock time. Per-agent aggregates record regret, simulations, CRR, discounted THINK index
and fallback counts to diagnose the N=64 adaptive baseline result. The global
heap exposes both raw and discounted indices; the current P4 local `ThinkDecision`
API exposes the discounted index only, so its raw index is not used in the
adaptive-baseline interpretation. Optional detailed decision logs are written
as compressed JSONL; the default full study stores per-agent aggregates to keep
result files manageable.

For every N, the analysis reports paired bootstrap 95% confidence intervals,
paired Cohen's dz, Wilcoxon signed-rank p-values and Holm-adjusted p-values
across the reported N-by-baseline comparison family. A development-only
precision calculation estimates the number of paired seeds required for a
95% CI half-width no larger than 10% of the observed paired effect, with a
minimum of 30 seeds. If that target requires an impractical sample size or is
not met, the report states so; the threshold is not weakened after seeing data.

## Separate equal-wall-clock experiment

`src/triage/experiments/run_phase5_equal_wallclock.py` compares the global heap
against equal split under the same allocator-compute wall-clock window for each
paired scenario seed and N. The timed region is the allocator call; environment
stepping and logging are excluded. Each completed decision epoch uses the same
simulation cap, but the faster method can complete more epochs and therefore
consume more total simulations within the same time. The report therefore
includes regret per decision, decisions per second, simulations per second and
regret per second. This experiment is not pooled with the equal-simulation
study.

All experiments are development-only. Frozen test seeds are not generated,
read, or used before the P8 freeze gate. The preregistration remains unfrozen.

## Profiling and optimisation

The allocator caches the KG-selected next action in each heap entry and reuses
it when the entry is popped; no state affecting that index changes while the
entry waits. P4 KG calculations avoid repeated posterior-mean evaluation and
unnecessary candidate-value matrix construction. P4 decomposition rollouts
are vectorised while retaining the same EVPI and computational-regret
estimands. The vectorised Monte-Carlo sampler uses a different deterministic
random stream from the historical implementation, so old pilot numbers are
not bitwise comparable; the estimator definition and seed determinism are
preserved.

## Known limitations

- P4's THINK index is a myopic Monte-Carlo KG/VOC heuristic, not an exact
  Bayes-optimal value of computation.
- The Arena-N oracle used for this P5 study is a known-policy one-step
  decision oracle, not an exact full-match oracle.
- A precision target is a planning criterion, not proof of scientific
  superiority; frozen test-seed evaluation remains a later phase.
- A negative or mixed result is an acceptable research outcome and must be
  reported rather than tuned away.
