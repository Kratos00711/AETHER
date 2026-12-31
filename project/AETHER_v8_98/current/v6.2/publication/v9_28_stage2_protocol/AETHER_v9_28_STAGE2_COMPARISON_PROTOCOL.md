# AETHER v9.28 — Stage 2 prospective comparison protocol

**Prepared:** 2026-12-06  
**Parent:** v9.27 bounded-lookahead trade-off audit  
**Active branch:** `current/v6.2`  
**Status:** protocol specification assembled; **NOT YET FROZEN FOR CONFIRMATORY EXECUTION**  
**Execution authorization:** NONE. No confirmatory seeds or confirmatory runs are authorized by this document.

## 1. Purpose and separation of experimental panels

This protocol defines the comparisons needed for the five-stage completion plan. It deliberately separates tasks that do not share a common decision problem. A single pooled leaderboard or cross-panel effect estimate is prohibited.

1. **BMPS-native Beta–Bernoulli metalevel panel:** compare BMPS with the AETHER-derived horizon-aware candidate on the same finite-horizon computation problem.
2. **Track B v4 allocation panel:** compare the AETHER adaptive allocator with a pair-aware fixed-prior allocator; retain equal split only as a secondary diagnostic.
3. **Dynamic VOC panel:** protocol shell only. No confirmatory comparison until a source-faithful graph-MCTS implementation and semantic validation exist.
4. **External/semi-external BBRL panel:** out of scope for this freeze; requires task, algorithm, licensing, and interface selection.

Track A remains the historical preregistered negative result. Track B corrected results remain an internal replication / synthetic positive-control result, not independent confirmation. Neither is overwritten or pooled with new panels.

## 2. Frozen candidate specification for BMPS development-to-comparison transition

The v9.27 development grid supports depth 2 as the provisional candidate: 75/75 first-action agreements, mean exact policy-value gap 0.000052, maximum gap 0.001667 on the tested grid. These are development-grid results, not confirmatory evidence.

- Candidate: bounded Bellman lookahead, depth = 2, terminal value = posterior-best-arm mean, exact task-specific computation cost and mandatory STOP convention.
- Reference: exact finite-horizon `exact_meta_dp` on states where exact solution is tractable.
- BMPS comparator: published BMPS method only when the implementation passes source-semantic review. A local approximation must be labelled as such and cannot be called canonical BMPS.
- Task contract inherited from v9.16: independent Beta beliefs initialized at Beta(1,1); one computation action per arm plus STOP; posterior-predictive Bernoulli updates; computation reward `-lambda`; STOP reward `max_i alpha_i/(alpha_i+beta_i)`; arm counts k in {2,3,4,5}; total horizon h=25 including final STOP, at most 24 computations.
- Candidate cost grid: {1e-4, 3.16227766e-4, 1e-3, 3.16227766e-3, 1e-2, 3.16227766e-2, 1e-1}. This remains a replication grid, not claimed to be the exact author grid; author-source ambiguity must be disclosed.

## 3. Hypotheses and estimands

### H-BMPS-1: decision quality under matched metalevel task

Primary estimand, separately for each k and cost condition:

`Delta_BMPS = E[Return_AETHER-depth2 - Return_BMPS]`.

Return is posterior-best-arm mean at STOP minus accumulated computation costs. The latent selected-arm mean minus costs is secondary and cannot replace the primary reward.

- Direction: unknown a priori; positive favours the AETHER candidate.
- Independent unit: paired latent world / episode, not individual within-episode computation decisions.
- Primary analysis: paired mean difference and two-sided 95% paired bootstrap interval, 10,000 resamples; paired t-test sensitivity analysis.
- Multiplicity: Holm family-wise alpha 0.05 across the four k strata for the primary family. Cost-specific contrasts are secondary unless an aggregate is separately frozen before execution.
- Report all strata and costs, including null, negative, timeout, and failed outcomes.

### H-BMPS-2: approximation validity against exact oracle

For states where exact DP is tractable, compare depth-2 first actions and exact policy values against the exact finite-horizon oracle.

- Primary metrics: first-action agreement; exact policy-value gap `V_exact - V_depth2`.
- Direction: agreement should be high; value gap should be nonnegative and small. No hypothesis test is needed for deterministic exhaustive state grids; report exact counts and maxima.
- This validates approximation fidelity, not superiority over BMPS.

### H-TRACKB-1: adaptive allocation versus pair-aware fixed allocation

Primary estimand: `Delta_TB = E[terminal_reward_AETHER - terminal_reward_pair-fixed]` on paired, independently sampled task roots.

- Primary comparator: pair-aware fixed-prior allocation chosen before screen outcomes, using the same prior/stake information available to AETHER.
- Secondary comparator: historical equal-share `[2,2,1,1]`; diagnostic only.
- Primary outcome: terminal expected parity reward minus registered query costs, computed with policy-visible information only.
- Direction: positive under informative screens and heterogeneous stakes; zero or negative is possible where fixed ranking is sufficient or adaptive costs dominate.
- Analysis: paired bootstrap 10,000 resamples; paired t-test sensitivity; two-sided 95% interval. If Track B and BMPS are jointly claimed as a confirmatory family, Holm correction across the predeclared primary contrasts.

## 4. Resource accounting

No unlike native counters will be collapsed into one synthetic scalar.

Report separately:

1. Native method work counters, with exact definitions and units.
2. Number of computation actions / posterior updates / model evaluations, where applicable.
3. End-to-end wall-clock time on identical hardware and software environment.
4. Process CPU time.
5. Peak RSS and GPU memory only when directly measured; otherwise mark unavailable.
6. Offline training/tuning cost, validation cost, and held-out inference cost separately.

Required panels: (a) equal native-work cap with native counters visible; (b) equal wall-clock cap on identical machine; (c) unconstrained quality-versus-resource curves. Joint-cap claims are allowed only when every included resource dimension is measured for every method. Cross-machine timing claims require at least two machines and repeated runs; otherwise timing claims are local-harness-only.

## 5. Data coupling and information boundary

- Pre-generate latent worlds and per-arm potential Bernoulli outcomes for paired methods when the coupling preserves each method's marginal task distribution.
- Keep policy decision RNG separate from evaluator latent-world and outcome streams.
- Policies may receive only declared observable posterior state, legal actions, horizon, and cost. Latent means and future potential outcomes are evaluator-only.
- Mutation test: randomize latent values while holding policy-visible inputs fixed; actions, policy scores, and stopping decisions must remain unchanged.
- No evaluator-side latent leakage, tuning on held-out outcomes, outcome-dependent exclusions, or post-hoc seed replacement.

## 6. Sample size and seed policy

### BMPS

Use 2,000 held-out paired episodes per k/cost condition as the initial fixed replication target, matching the previously documented source-reported test episode count. This is a replication target, not a guarantee of adequate power. Before confirmatory execution, a blinded variance-only feasibility/power check must either validate 2,000 or increase it; it may not reduce N after outcome inspection. Training and selection budgets must be matched and reported. The prior ambiguity about 5,000 selection episodes (pooled versus per shortlisted candidate) must be retained as two labelled sensitivity variants unless resolved from the primary source.

### Track B

Sample size remains BLOCKED. A blinded variance-only power calculation is required because the independent-root variance and target minimum detectable effect have not been established in the current record. Existing 64-root contrasts are exploratory and cannot be reused as confirmatory data. Freeze N before generating confirmatory seeds.

### Seeds

- No seed values are minted in v9.28. Seed generation is deferred until source fidelity, sample sizes, power, resource caps, adapter hashes, and analysis scripts are approved.
- At execution authorization, generate fresh OS-entropy seeds, record them in immutable panel-specific manifests, and hash those manifests before any held-out outcomes are opened.
- Before generation, run an archive-wide seed inventory and exact disjointness check against historical seed manifests and raw seed fields. Any ambiguous or unparseable seed source is a blocker, not silently ignored.
- Development seeds, tuning seeds, validation seeds, and confirmatory test seeds must be disjoint.

## 7. Statistical reporting and exclusions

- Report raw paired differences, mean/median, standard deviation, confidence intervals, independent-unit count, and every predeclared condition.
- Bootstrap resamples: 10,000 primary; 5,000 and 20,000 stability checks.
- Two-sided alpha 0.05; Holm adjustment for the declared primary family.
- No post-hoc subgroup claims. Regime maps are descriptive unless their contrasts are preregistered.
- Retain crashes, timeouts, failed methods, and missing resource measurements. Exclude only independently documented infrastructure corruption under rules fixed before execution; report every exclusion.
- No p-values for deterministic analytic constants or exhaustive deterministic oracle grids.

## 8. Dynamic VOC and external validity gates

Dynamic VOC is not authorized for confirmatory comparison in this protocol. The retained restricted independent-Gaussian tree is not sufficient to claim canonical Dynamic VOC. Required before a new protocol version: source-faithful MCTS graph semantics, dependencies, stochastic transitions, rollout/closure rules, legal computation actions, terminal root choice, deterministic toy-graph exact checks, and numerical convergence validation.

BBRL is also not authorized. Select one task family, exact algorithm versions, licenses, common interface, prior/reward/horizon semantics, and independent semantic reviewer before writing its confirmatory protocol.

## 9. Freeze checklist and blocking conditions

| Gate | Requirement | Status |
|---|---|---|
| P1 | BMPS task and reward semantics documented | Defined; source ambiguities remain |
| P2 | Depth-2 candidate frozen for evaluation | Provisional; Stage 1 reviewer sign-off pending |
| P3 | BMPS comparator semantic fidelity | BLOCKED pending source-level review |
| P4 | Track B pair-aware baseline implementation and semantic tests | BLOCKED pending code audit |
| P5 | BMPS sample-size/power validation | BLOCKED pending blinded variance-only check |
| P6 | Track B sample size/power | BLOCKED |
| P7 | Archive-wide seed inventory and disjointness | NOT RUN; no seeds generated |
| P8 | Resource measurement parity | PARTIAL; unavailable dimensions must be instrumented or claims scoped |
| P9 | Analysis scripts and environment lock hash-bound | NOT COMPLETE |
| P10 | Independent statistical/domain review | PENDING |
| P11 | Explicit user execution authorization | NOT GRANTED |

**Decision:** `STAGE_2_PROTOCOL_SPECIFIED_BUT_NOT_FROZEN_FOR_CONFIRMATORY_EXECUTION`.

The protocol text and current gate may be hash-bound as a design snapshot. Hashing is not preregistration, independent review, or execution authorization. Confirmatory seeds and runs remain prohibited until all blocking gates are closed and explicit authorization is given.

## 10. Expected-sign summary

| Panel | Primary contrast | Expected direction |
|---|---|---|
| BMPS | AETHER depth-2 return − BMPS return | Unknown; positive only if candidate improves value under matched resources |
| Track B | AETHER adaptive reward − pair-aware fixed reward | Positive under informative screens/heterogeneous stakes; otherwise zero or negative |
| Dynamic VOC | Dynamic VOC regret − AETHER regret | Unknown; no test until faithful implementation |
| BBRL | AETHER − selected task-native baseline | Unknown; external validity may fail |
