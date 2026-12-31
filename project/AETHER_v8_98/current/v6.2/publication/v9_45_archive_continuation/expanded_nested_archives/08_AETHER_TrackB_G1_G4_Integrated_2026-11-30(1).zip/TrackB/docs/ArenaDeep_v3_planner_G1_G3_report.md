# Arena-Deep v3 — posterior-sampled planner and compute-matched diagnostics

**Date:** 30 November 2026  
**Status:** development-only. No confirmatory roots or runs.

## 1. Posterior-sampled planner

Implemented `src/triage_b/posterior_sampling_v3.py`. At each public decision state it:
1. Samples a latent context-probability vector from the current Beta posterior.
2. Evaluates each legal root action by a full-episode rollout under that sampled model.
3. Uses a sampled-parameter greedy continuation, updating public pseudo-counts after each simulated outcome.
4. Averages full-episode returns by root action and selects the best estimated action.
5. Returns an action based only on public state. The simulator's true latent parameter is never passed to the planner.

The planner records completed rollouts, actual simulated transitions, and planning wall-clock. `make_public_policy` replans at every observed decision. Stable state-seed mixing replaces process-randomized Python `hash()` for reproducible policy randomness.

**Important limitation:** this is a posterior-sampled full-episode rollout planner, not MCTS and not canonical BAMCP. The continuation policy is sampled-model greedy, so the algorithm is an approximate rollout policy class.

## 2. Larger branching graph

Development graph: 8 projects in layers (2, 3, 3), 3 latent contexts, horizon 5. The exact Bayes-adaptive DP completed and returned value 1.383723. Payoff-range × horizon normalization denominator: 3.250000.

Evaluation used 120 independent latent-world roots and 2 episodes per root, with common random numbers across methods.

### Planner budget sensitivity

| Method | Mean reward | World-clustered SE | Evaluation wall time |
|---|---:|---:|---:|
| Posterior rollout, 16 rollouts/decision | 1.36947 | 0.02852 | 0.821 s (80 roots) |
| Posterior rollout, 32 rollouts/decision | 1.39273 | 0.02212 | 2.203 s (120 roots) |
| Posterior rollout, 64 rollouts/decision | 1.36628 | 0.02725 | 2.942 s (80 roots) |
| B1 | 1.37723 | 0.02336 | 0.012 s (120 roots) |
| Expectimax depth 1 | 1.37723 | 0.02336 | 0.012 s (120 roots) |
| Expectimax depth 2 | 1.39158 | 0.02364 | 0.023 s (120 roots) |
| Expectimax depth 3 | 1.38623 | 0.02271 | 0.030 s (120 roots) |

The initial budget-32 comparison with depth-2 expectimax had paired raw improvement 0.001146, 95% CI [-0.02499999999999999, 0.027146874999999966]. The normalized improvement was 0.000353, far below the predeclared G1 margin 0.02.

### Closely compute-matched comparison

Posterior rollout at 30 rollouts per decision used 108,000 simulated transitions. Depth-2 expectimax used 107,040 transition-proxy operations. Paired held-out result:

- Posterior rollout mean: 1.379333
- Expectimax depth-2 mean: 1.391583
- Difference (rollout minus expectimax): -0.012250
- 95% paired root-bootstrap CI: [-0.03643750000000002, 0.011794270833333299]
- Normalized difference: -0.003769
- Positive roots: 48/120
- Rollout policy evaluation wall time: 0.964s
- Expectimax decision computation time: 0.008s

This is not equal-wall-clock: expectimax is substantially faster in this implementation. The rollout planner did not beat depth-2 expectimax at approximately matched transition counts. **G1 is not passed.** The planner is a valid implementation milestone, but its current continuation policy is not competitive.

## 3. G3 simulation-count allocator diagnostic

Six heterogeneous agents were evaluated at per-decision rollout budgets 8, 16 and 32. Total rollout budget was fixed at 96. The learned allocator selected budgets using marginal reward gains estimated on 12 development roots. The oracle-curve allocator used 40 separate development roots. Both were evaluated on 40 held-out roots, with one episode per latent world.

| Allocation | Budgets | Held-out mean reward | Actual simulated transitions | Sum of policy-evaluation wall time |
|---|---|---:|---:|---:|
| Equal | [16, 16, 16, 16, 16, 16] | 1.309119 | 57,360 | 0.513s |
| Learned | [32, 8, 8, 32, 8, 8] | 1.368881 | 56,388 | 0.456s |
| Oracle curve | [16, 8, 32, 16, 16, 8] | 1.383377 | 57,360 | 0.469s |

Learned versus equal: improvement 0.059762, paired root-bootstrap 95% CI [0.009916614583333322, 0.11004197916666664], positive roots 24/40.

Oracle-curve versus equal: improvement 0.074258, paired root-bootstrap 95% CI [0.023639166666666718, 0.12356328124999996], positive roots 27/40.

This is encouraging development evidence for the learned allocator and out-of-sample headroom. But the held-out sample is small, and although rollout count is fixed, actual transition counts vary slightly across allocations. It is not yet formal G3. A stronger study must use more independent roots, preregister the agent family, and equalize actual transitions (and separately end-to-end time) more tightly.

## 4. Gate decisions and remaining work

- **G1: not passed.** The simulation planner did not outperform depth-2 expectimax under closely matched transition counts; the normalized effect was below 0.02 and the paired interval included zero. The current rollout continuation is too weak and too slow.
- **G3: promising pilot only, not passed.** The learned allocator improved held-out mean reward with a positive paired interval, but the design remains a small development diagnostic and actual transition costs are not exactly equal.
- **G4: not passed.** No faithful BMPS, dynamic VOC, canonical IDS or independent BAMCP implementations have been audited. The proposed method and expectimax have not yet received a complete independent tuning-budget audit.
- **G5: not passed.** We measured policy-evaluation and planner times, but not a complete confirmatory pipeline with allocation, environment stepping, logging, checkpoints, analysis, and external benchmark.
- **G6: blocked.** No confirmatory manifest or freeze created. This is correct because the gates are not ready.

A rough paired-sample calculation using the observed G1 variance gives approximately 40 independent roots to detect a normalized effect of 0.02 at 80% power under a normal approximation. This is only a planning approximation; the observed effect against depth-2 expectimax is near zero, so increasing sample size alone is not a remedy.

## 5. Test and integrity record

- TrackB-local tests: 41 passed.
- No confirmatory roots generated or consumed.
- P0–P11 and Track A reference material remains read-only.
- Results are all development-only and are not confirmatory claims.
