# AETHER v6 — Preregistration Draft (NOT FROZEN)

**Protocol date:** 2026-12-01  
**Status:** development protocol only. No v6 confirmatory seed manifest has been generated. No confirmatory result exists.  
**Supersedes:** none of the historical protocols; applies only to the new v6 cycle.

## 1. Research question

Does separating (i) value lost because the decision-maker lacks information about the latent environment and (ii) value lost because its computation is limited improve the choice between acquiring information, performing additional computation, and acting under a shared resource budget, relative to faithful established methods?

## 2. Primary scientific claim under test

AETHER's potential contribution is an integrated meta-decision rule that evaluates external information actions against internal computation actions using separate marginal reductions in EVPI and computational regret. It is not a claim that regret decomposition, MCTS, value of computation, IDS, KG, or Bayesian planning are individually new.

## 3. Benchmark suite and role-specific comparisons

A single universal leaderboard is prohibited because the methods choose different kinds of actions.

### B1 — Sequential Bayesian control
- Persistent unknown transition/reward parameter per episode; finite horizon; history-dependent policy; delayed reward and explicit information actions.
- Exact Bayes-adaptive DP on tractable instances.
- Required methods: exact posterior-mean greedy, depth-d expectimax with frozen leaf evaluator, independent canonical BAMCP, AETHER compute/information meta-policy.
- Metrics: expected return, Bayes regret to exact DP (small) or calibrated reference (large), simulations, posterior queries, total runtime.

### B2 — Computation-selection tree
- Known transition structure; uncertain leaf action values; Gaussian prior and noisy rollout computations, matching the bandit-tree assumptions of Sezener & Dayan.
- Required methods: UCT, static VOC-greedy, dynamic VOC-greedy, BMPS on its canonical metalevel task, AETHER THINK.
- Metrics: Bayesian simple regret, selected computation sequence, computation count, CPU/wall-clock.

### B3 — Bayesian information acquisition
- Canonical Bernoulli and correlated-arm bandit tasks with known reward feedback model.
- Required methods: canonical IDS, variance-based IDS, KG, Thompson sampling, greedy, and AETHER's information-side policy where its action semantics are identical.
- Metrics: cumulative Bayesian regret, terminal simple regret, mutual information about optimal action, EVPI reduction, wall-clock.

### B4 — Shared-budget allocation
- Heterogeneous agents/projects with common total simulation/observation budget and deadlines.
- Required methods: AETHER marginal-component allocator, equal split, fixed prior/stake, random feasible, BMPS where its metalevel state is representable, Dynamic VOC where computation-tree assumptions hold, oracle upper bound (diagnostic only).
- Metrics: normalized regret, fairness (Jain index), minimum share, throughput, timeout rate, p50/p95/p99 latency.

## 4. AETHER method and ablations

- Full: choose among COMPUTE (expected reduction in R_comp per cost), PROBE/OBSERVE (expected reduction in EVPI per cost), and ACT/STOP.
- Compute-only ablation: disable information actions.
- Information-only ablation: disable internal computation actions.
- Component-blind ablation: use a single combined scalar/CRR policy, reported only as an ablation.
- Fixed-budget/equal-split baseline.
- Oracle allocation is a non-deployable upper bound and never counted as a competitor.

The full method must estimate the expected *marginal reduction* in each component under the actual posterior and computation process. It may not use hidden true parameters, latent labels, or oracle marginal values.

## 5. Baseline fidelity

Each named baseline must implement the canonical algorithm in the role for which it was published. A proxy is not accepted under the original name. BMPS uses its published VOI1/VPI/VPI-sub/cost features and Bayesian optimization of constrained weights. Static/Dynamic VOC use the paper's \(\phi_n\)/\(\psi_n\) value functions and VOC definition. IDS minimizes squared expected one-step regret divided by mutual information about the optimal action; V-IDS uses the published variance-based information ratio. KG uses expected increase in the best posterior-mean terminal decision value after one observation. BAMCP samples one model from the posterior per simulation, holds that model fixed along the simulated trajectory, uses UCT, and updates search values from simulation returns.

For every implementation: cite the exact paper/version, record deviations, add unit/property tests, and validate on at least one canonical toy problem before using it in AETHER comparisons.

## 6. Budget matching

Report separate matched-simulation and matched-end-to-end-wall-clock comparisons. End-to-end time includes posterior inference, planner, meta-controller/allocator overhead, environment stepping, and logging. A wall-clock deadline is enforced by an external supervisor that terminates the worker process at the threshold; no post-hoc penalty after work finishes. Report both unconditional quality with timeout fallback and quality conditional on completion.

## 7. Gate sequence (development only until freeze)

- G0: mathematical estimand review. Current status: AI-only review; independent human expert review remains outstanding.
- G1: computation-necessity gate. A genuine simulation planner must beat both B1 and depth-d expectimax by a practical margin with paired root-cluster CI lower bound above zero. No chance-level alias may stand in for either baseline.
- G2: estimator calibration against exact Bayes-adaptive DP on small instances; plot error vs sample count and bound reference error.
- G3: oracle allocation headroom over equal split. If no headroom, drop allocation superiority claim.
- G4: baseline correctness and equal tuning-effort audit.
- G5: full runtime/power feasibility before freeze.
- G6: hash-bind final protocol, code, config and fresh disjoint confirmatory seeds before the one-shot run.

Numerical margins, sample sizes and tuning grids will be frozen only after development pilots. They may not be selected or changed after confirmatory outcomes are inspected.

## 8. Inference

Paired root-seed design; seed-cluster bootstrap confidence intervals; Holm correction across the primary family. Primary endpoints are: (i) AETHER full vs best applicable canonical baseline on B1, (ii) AETHER THINK vs Dynamic VOC/BMPS on B2, and (iii) AETHER integrated resource policy vs strongest deployable component baseline on B4. B3 is a role-specific secondary test of information-side behavior. Report all effect sizes, CIs, p-values, runtime, timeouts, and negative outcomes.

## 9. Seed and data integrity

Historical P9/v4/v5 seed families and raw outputs are immutable and excluded from v6. Development roots are tracked in `results/dev/seed_ledger_v6.json`. Confirmatory roots will not be generated until G0–G5 pass and the protocol/source hashes are frozen. Any started/inspected confirmatory chunk is never replayed.

## 10. Current limitations and stop rules

The present v6 source is a prototype. BMPS is implemented for its canonical one-parameter Beta-Bernoulli prediction benchmark; IDS/V-IDS/KG are implemented for independent Beta-Bernoulli arms; static/dynamic VOC are implemented for an independent-Gaussian deterministic bandit-tree; the Arena-Deep BAMCP candidate is not yet accepted as canonical until it passes further reference tests. None of these task-specific implementations by itself demonstrates a unified AETHER advantage.

If G1, G3, or baseline fidelity fails after three documented development redesigns, no confirmatory run will be conducted for the affected claim. Report the gate failure as a result.


## v6.1 benchmark semantics amendment — not frozen

The Stateful Arena PROBE action is now a paid batch diagnostic with `probe_batch_size=3`, returning the number of successes among three conditionally independent Bernoulli trials under the persistent context parameter. HARVEST remains one Bernoulli outcome and reward. The posterior update is Beta-Binomial. The old single-observation PROBE model made PROBE dominated by HARVEST and is not used for v6.1 claims.

The BAMCP implementation now registers each expanded child information state in the UCT tree before rollout. All pre-repair BAMCP pilots are invalid for canonical-fidelity/performance claims. The corrected G1 development pilot 83001–83032 did not beat depth-2 expectimax; G1 remains blocked. No confirmatory seeds have been generated.
