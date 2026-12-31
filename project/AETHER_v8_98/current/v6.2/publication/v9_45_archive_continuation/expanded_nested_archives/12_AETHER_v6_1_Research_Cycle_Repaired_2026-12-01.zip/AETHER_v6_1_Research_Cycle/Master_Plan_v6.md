# AETHER v6 — Master Research Plan

**Status:** active development cycle, 1 December 2026.  
**Purpose:** test the distinctive AETHER hypothesis with faithful, role-appropriate published baselines.  
**Historical integrity:** P0–P11, Track A, Track B v4/v5, and all historical confirmatory data remain read-only. This v6 directory is a separate research cycle.

## 1. Central hypothesis

AETHER's proposed distinction is not the regret identity by itself. The hypothesis is that explicitly separating model-information regret (EVPI) from computation regret (R_comp) can improve the meta-decision between obtaining external information, spending internal computation, and acting, particularly when resources must be shared across decisions.

The falsifiable question is:

> Under matched information, simulation, and end-to-end time budgets, does a component-aware meta-policy choose more valuable information/computation actions and achieve lower decision regret than the strongest applicable published methods and their ablations?

## 2. Mathematical foundation

See `docs/Regret_Decomposition_v6.md`. The population identity is finalized for a sequential finite-horizon policy class, with a same-information-structure perfect-information oracle, independent planner randomization, and explicit averaging over replanning randomness. Exact values are required for small-instance calibration; large-instance reference-relative components must carry error bounds. Human expert review is outstanding.

## 3. Role-specific benchmark suite

A universal leaderboard is inappropriate because the named methods choose different action types.

- **Sequential Bayesian control:** exact Bayes-adaptive DP, B1, depth-d expectimax, canonical BAMCP, AETHER full meta-policy.
- **Computation selection:** BMPS, Static VOC, Dynamic VOC, UCT, AETHER THINK.
- **Information acquisition:** canonical IDS, V-IDS, KG, Thompson sampling, greedy, AETHER information-side action.
- **Shared resource allocation:** AETHER marginal-R_comp allocator, equal split, fixed prior/stake, random feasible, and oracle upper bound (diagnostic only).

Every comparator must be run only where its published formulation applies. IDS/KG are object-level information policies; BMPS/VOC select computations; BAMCP selects actions in a Bayes-adaptive planning tree. Results are reported in separate, interpretable panels and then in the integrated meta-decision task.

## 4. v6 implementation status

| Component | Current implementation | Status / qualification |
|---|---|---|
| Regret decomposition | Sequential finite-horizon theorem, assumptions, reference-error bounds | Mathematical specification complete; human review outstanding |
| BMPS | Canonical one-parameter and multi-option Beta-Bernoulli metalevel tasks; VOI1/VPI/VPI-sub/cost; GP Bayesian optimization | Implemented and unit-tested; tuning and performance parity not established |
| Static VOC | Static \(\phi_n\) values and VOC-greedy for independent Gaussian leaf values | Implemented; Monte Carlo VOC estimator; reference comparison needed |
| Dynamic VOC | Dynamic \(\psi_n\) values and VOC-greedy for independent Gaussian leaf values | Implemented; nested Monte Carlo; estimator error needs calibration |
| IDS | Squared expected regret / mutual information about optimal arm | Implemented for independent Beta-Bernoulli arms with posterior Monte Carlo |
| V-IDS | Variance-based information ratio | Implemented for independent Beta-Bernoulli arms with posterior Monte Carlo |
| KG | Exact one-step KG for independent Beta-Bernoulli arms | Implemented and unit-tested |
| BAMCP | Independent root-sampled UCT MCTS, one posterior model per simulation, held fixed per trajectory | Implemented; converges to exact action on a tiny calibration case; broader validation pending |
| Exact Bayes-adaptive DP | Finite-horizon DP in Arena-Deep | Candidate oracle; small-instance use only until independent cross-check complete |
| AETHER meta-action router | Compares expected R_comp reduction/cost vs EVPI reduction/cost and ACT | Prototype; full end-to-end estimator/runner integration pending |
| AETHER shared allocator | Greedy marginal R_comp reduction per cost with minimum-share floor and deadlines | Prototype; full integration and matched-budget tests pending |
| H4 deadline | Parent process supervisor terminates worker at cutoff | Implemented and unit-tested; no confirmatory H4 run yet |

## 5. Development findings so far

See `results/dev/Development_Report_v6.md` and raw JSON files in `results/dev/`.

- The initial Arena-Deep pilots show a clear gap between B1 and both planning methods, but BAMCP has not reliably beaten depth-2 expectimax. G1 therefore has not passed.
- BMPS is implemented on the canonical multi-option metalevel task. The first development runs show BMPS below the exact metalevel-DP value and not consistently above meta-greedy. This is a tuning/implementation diagnostic, not a confirmatory claim.
- IDS/V-IDS/KG bandit pilots are development-only; no inferential superiority claim is made.
- Static/Dynamic VOC and UCT pilots are development-only; no inferential superiority claim is made.

## 6. Gates before confirmatory data

1. **G0:** human expert review of the sequential decomposition and oracle information structure.
2. **G1:** a genuine full simulation planner beats both exact posterior-mean greedy and separately implemented depth-d expectimax by a pre-set practical margin on development roots.
3. **G2:** EVPI/R_comp estimators calibrated against exact Bayes-adaptive DP; reference error bounded.
4. **G3:** oracle shared allocation has material headroom over equal split.
5. **G4:** baseline fidelity tests and equal tuning-budget audit complete.
6. **G5:** power and end-to-end runtime feasible; parent-enforced deadline tested on pinned hardware.
7. **G6:** preregistration, source, configs and disjoint confirmatory seed manifest hash-frozen before any confirmatory run.

If a gate fails, no confirmatory run is allowed for the dependent claim. Margins cannot be loosened after outcomes are observed. All development changes are logged.

## 7. Matched comparisons

- Same public posterior, environment instance, exogenous seed streams, observation access and action constraints.
- Equal simulation count and equal end-to-end wall-clock reported separately.
- End-to-end time includes posterior inference, planning, meta-controller, environment transitions, scoring and logging.
- Deadline enforcement is parent-process termination, not post-hoc timing penalty.
- Report timeout fallbacks, throughput, p50/p95/p99/max latency, fairness and minimum resource share.
- Tuning budget is equalized by number of configurations, development roots and objective. Method-specific required tuning is disclosed.

## 8. Fresh preregistered study

`prereg/prereg_v6_draft.md` is a draft, not a freeze. No v6 confirmatory seed manifest exists. The current runs are development pilots only. Confirmatory seeds will be generated only after G0–G5 pass and the protocol is hash-bound.

## 9. Publication decision rule

- Positive result: only bounded claims for benchmark/conditions where all gates pass and the relevant canonical baseline suite is complete.
- Mixed result: report component-wise and benchmark-wise outcomes without pooling.
- Negative result: report a validated testbed and faithful baselines, if gates pass; a failed gate is a methods result, not a superiority claim.
- No claim of state of the art, generality, or novelty beyond what the evidence supports.


## v6.1 audit amendment — 1 December 2026

A further source-level audit found and repaired two material defects: (1) BAMCP child states were not registered in the UCT tree after rollout expansion, preventing later simulations from traversing deeper nodes; (2) PROBE and HARVEST had identical one-sample observation semantics, making PROBE dominated. v6.1 registers expanded child nodes and defines PROBE as a three-trial Beta-Binomial diagnostic batch while HARVEST remains a single reward-bearing observation.

The corrected G1 development pilot (32 roots, H=8/K=4, BAMCP 1,024 simulations) still does not beat depth-2 expectimax: paired mean difference -0.25125, bootstrap 95% interval [-0.931875, 0.445]. G1 remains not passed. Pre-repair BAMCP and pre-batch PROBE pilots are preserved but invalid for claims under v6.1 semantics. See `docs/BAMCP_Fidelity_Audit_v6_1.md`, `docs/Audit_Repair_Addendum_v6_2026-12-01.md`, and `docs/Research_Program_Integration_Plan_v6.md`.
