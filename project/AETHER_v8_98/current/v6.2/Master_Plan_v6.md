# AETHER v6 — Master Research Plan

**Status:** active development cycle, 4 December 2026; latest software checkpoint v6.93.  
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
- **Computation selection:** BMPS, Static VOC, Dynamic VOC, a restricted hierarchical-UCB diagnostic heuristic, and AETHER THINK. Canonical UCT/MCTS remains a required but not yet implemented baseline for the Sezener–Dayan search-graph setting.
- **Information acquisition:** canonical IDS, V-IDS, KG, Thompson sampling, greedy, AETHER information-side action.
- **Shared resource allocation:** AETHER marginal-R_comp allocator, equal split, fixed prior/stake, random feasible, and oracle upper bound (diagnostic only).

Every comparator must be run only where its published formulation applies. IDS/KG are object-level information policies; BMPS/VOC select computations; BAMCP selects actions in a Bayes-adaptive planning tree. Results are reported in separate, interpretable panels and then in the integrated meta-decision task.

## 4. v6 implementation status

| Component | Current implementation | Status / qualification |
|---|---|---|
| Regret decomposition | Sequential finite-horizon theorem, assumptions, reference-error bounds | Mathematical specification complete; human review outstanding |
| BMPS | Canonical one-parameter and multi-option Beta-Bernoulli metalevel tasks; VOI1/VPI/VPI-sub/cost; GP Bayesian optimization | Implemented and unit-tested; tuning and performance parity not established |
| Static VOC | Static \(\phi_n\) values and one-step VOC-greedy | v6.25 adds stochastic-transition PST recursion and one-step Definition 3 VOC(phi) for correlated Gaussian leaf posteriors; UCT rollout sample generation and full paper protocol still absent |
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


## v6.6 execution update — IDS/V-IDS/KG

- Fixed the V-IDS conditional expected reward calculation after source audit against Russo & Van Roy's variance-based information ratio.
- Added direct posterior-sample reconstruction tests and MC convergence diagnostic.
- Added exhaustive one-step Beta-Bernoulli KG reference checks.
- Current next actions: expand IDS/V-IDS posterior-state reference grid; audit KG task horizon applicability; then return to BMPS paper-scale k=2..5 and VOC numerical reference tests.
- No gate is passed by this update; G4 remains open.


## v6.7 execution update — IDS/V-IDS mixture optimizer

- Replace per-pair bounded scalar optimization with closed-form candidate evaluation.
- Validate against dense independent pair grids and randomized k=2..8 action vectors.
- Keep IDS mutual-information and V-IDS variance-information interpretations distinct.
- Next: canonical posterior-state feature and policy-level validation; then KG horizon suitability and BMPS/VOC full protocols.
- No scientific gate is upgraded by this numerical optimizer validation.

## v6.8 development update (2026-12-01)

IDS/V-IDS posterior statistics now have an independent adaptive-quadrature Beta-Bernoulli reference. Eight posterior states were checked at 500,000 Monte Carlo draws each; maximum absolute discrepancies were 4.48e-4 (delta), 7.61e-4 (mutual information), 3.47e-4 (variance information), and 1.29e-3 (`pstar`). Full tests: 111 passed. This finite-grid diagnostic does not close G4; see `docs/IDS_VIDS_Quadrature_Validation_v6_8.md` and `results/dev/ids_quadrature_validation_v6_8.json`. Continue stress testing extreme Beta shapes and larger arm counts before policy-level matched-budget comparisons.

## v6.9 development audit (2026-12-01)

- Hardened the independent IDS/V-IDS Beta quadrature reference: QUADPACK integration warnings and non-finite estimates now cause explicit failure.
- Stress-tested extreme Beta shapes and 2–8 arm MC scaling; see `docs/IDS_VIDS_Extreme_Scaling_Audit_v6_9.md` and `results/dev/ids_extreme_scaling_v6_9.json`.
- Two very-small-shape cases remain unsupported by the current adaptive quadrature and are rejected. This limitation is preserved; G4 remains OPEN.
- Test suite: 112 passed. No confirmatory seeds generated.


## v6.13 operational note

The test harness received a runtime-only adjustment: dense optimizer grid evaluation is vectorized without changing the grid, and the VOC paired-pilot unit test is now a small wiring smoke test. Full aggregate suite remains NOT VERIFIED because it exceeded 300 seconds. This does not alter any scientific gate. Next execution priority: profile remaining aggregate runtime, then return to G4 canonical baseline task/policy fidelity and matched tuning/runtime parity.


## v6.15 execution update — BMPS horizon semantics (2026-12-02)

A canonical source audit found an off-by-one in BMPS task horizon semantics. Callaway et al. define h as total metalevel actions with the last action forced to STOP, so the maximum number of computations is h-1. Repaired the one-parameter and multi-option episode evaluators and exact DP. Targeted BMPS tests: 16 passed; compileall passed; aggregate test suite exceeded the 300-second limit and is NOT VERIFIED. The paper-scale BO/selection/test schedule and full k=2..5, h=25, cost-grid replication remain open. G4 remains open; no confirmatory seeds.

## v6.16 audit amendment — BMPS reproduction protocol

A staged BMPS multi-option experiment runner now encodes the paper-reported training, shortlist-selection, and held-out test episode budgets and explicitly audits partition disjointness. The BMPS episode simulator also uses domain-separated random streams for latent world draws, object-level outcomes, and posterior feature Monte Carlo. This is protocol infrastructure, not a completed replication. The BO optimizer implementation has not been established as source-equivalent to the authors' exact implementation, and the complete `k=2..5` / cost grid, exact-DP and blinkered comparisons, overhead accounting, and full-scale execution remain outstanding. G4 remains OPEN; no confirmatory seeds generated.


## v6.17 execution update — Static/Dynamic VOC deterministic reference

Added an independent adaptive-quadrature reference for the restricted independent-Gaussian deterministic root-group tree. It computes Gaussian expected maxima by CDF-product integration and Dynamic VOC by integrating over the posterior-mean innovation, splitting at the maximum-operation crossing. Five new tests plus the existing VOC tests pass (15 total). Three development MC cross-checks are recorded in `results/dev/voc_quadrature_crosscheck_v6_17.json`; one near-zero case has a negative finite-MC mean at 1.29 replicate SE from the positive reference and is retained unmodified. This is not full Sezener & Dayan MCTS fidelity: correlated priors, stochastic transitions, rollout closures, general search graphs, canonical benchmark examples, stopping-policy parity and wall-clock parity remain open. G4 remains OPEN; no confirmatory seeds. Full integrated suite not verified in this increment.


## v6.18 execution note — VOC policy semantics

Static/Dynamic VOC terminal decisions now follow their respective phi/psi value functions in the development pilot. A common expected-max sensitivity output is recorded separately. The stopping implementation distinguishes the source paper's all-candidate-VOC-zero condition from a noisy nonpositive-MC heuristic; actual computations consumed are reported. This is still a restricted Gaussian-tree audit, not full MCTS reproduction. Next: canonical paper examples and correlated-Gaussian/search-graph fidelity, then matched-budget policy comparisons.


## v6.19 — VOC comparator fidelity correction

The restricted root-group pilot's former `uct` comparator is a custom hierarchical-UCB heuristic, not canonical UCT/MCTS. New results label it `hierarchical_ucb`; the old function name is deprecated. It is excluded from canonical UCT claims. A faithful UCT baseline requires persistent child-state search trees, general transition/observation expansion, rollout closure, backups, and matched compute/runtime budgets.


### v6.19 — UCT baseline identity

The restricted Gaussian root-group comparator is `hierarchical_ucb`, not canonical UCT/MCTS. Canonical UCT for the Sezener–Dayan setting remains an outstanding implementation and acceptance task. Do not include the heuristic in a canonical UCT leaderboard row.

## v6.22 execution update — Gaussian metareasoning MDP integration (2026-12-02)

A restricted finite-horizon Gaussian metareasoning MDP now connects correlated linear-Gaussian posterior updates to generic UCT continuous transitions. States preserve exact posterior mean/covariance tuples without quantization; terminal value is the maximum posterior mean. Targeted tests (posterior + MDP + UCT) pass 19/19, including horizon-one UCT value comparison against an independent 500,000-draw reference. This is not canonical Sezener–Dayan partial-search-graph MCTS: generic random rollout remains, and paper-specific graph semantics, computation actions, rollout policy, benchmark reproduction and matched tuning/runtime remain open. No gate promotion or confirmatory seeds. See `docs/Gaussian_Metareasoning_MDP_v6_22.md`.

## v6.23 — Source-derived partial-search-tree semantics (2026-12-02)

The Sezener & Dayan (UAI 2020) source audit now has an executable restricted reference for its central Section 3 distinction: static `phi_n` (maxima after posterior-mean substitution) versus dynamic `psi_n` (expectation after recursively maximizing joint latent leaf values). Leaf computations are noisy observations of leaf state-action values and update their correlated Gaussian posterior. The Jensen/boxes counterexample and a one-computation form of Proposition 1 are tested. This is not yet the full paper algorithm. The paper's stochastic bandit-tree transitions (desired subtree with probability .75, alternate subtree with .25), VOC(phi) candidate selection, UCT-as-leaf-sampler, paper hyperparameter grid and matched evaluation remain required. See `docs/PST_Value_Semantics_Reference_v6_23.md`.

## v6.24 execution update — stochastic bandit-tree environment (2026-12-02)

Added `src/aether_v6/bandit_tree.py` implementing the source-reported complete binary depth-7 bandit-tree structure (128 arms), LEFT/RIGHT requested-subtree transition probability 0.75, correlated Gaussian latent arm means with mean 0.5 and Normal observation noise SD 0.1, and uncorrelated Uniform(0.45,0.55) latent means with Normal observation noise SD 0.01. Includes stochastic rollout sampling and exact bottom-up ground-truth root action values/objective simple regret. The RBF kernel's coordinate convention is not specified in the paper appendix; current code explicitly operationalizes it on binary path vectors with unit amplitude and length scale 1. This is not asserted to be author-code-equivalent. Targeted bandit-tree tests: 13 passed; combined bandit-tree/PST/Gaussian/UCT regression group: 36 passed; compileall passed. Full integrated suite NOT VERIFIED. No policy comparison, tuning grid, confirmatory seeds, or gate promotion. Next: implement stochastic-transition PST recursion and VOC(phi_n) candidate computation values; then connect UCT as the rollout-return sampler. VOC(psi_n) remains excluded from this stochastic bandit-tree benchmark in line with the paper's stated computational limitation. G4 remains OPEN / NOT PASSED.


## v6.25 source audit and implementation update — 2 December 2026

- Added stochastic-transition PST static-value recursion and one-step Definition 3 VOC(phi) estimator. The height-4 binary PST has 32 frontier state-actions and reconstructs the exact bandit-tree environment root Q-values when populated with exact frontier Q* values.
- Corrected Appendix D observation-noise interpretation: N(0,0.1) and N(0,0.01) are treated as variances (SD sqrt(0.1) and 0.1), consistent with the paper's Normal covariance notation and supplement. v6.24 historical outputs are preserved but not valid under corrected noise settings.
- Targeted combined tests: 41 passed in 10.49s; compileall passed. Full integrated suite exceeded 300s at approximately 57% progress and remains NOT VERIFIED.
- Still not complete Sezener–Dayan Algorithm 1: per-successor UCT-tree map, tree expansion and rollout-return observations are not integrated. Paper omits VOC(psi) in stochastic bandit-tree experiment due to cost; do not claim or add it as canonical paper benchmark.
- No gate promotion; G4 remains OPEN / NOT PASSED. No confirmatory seeds generated.

## v6.27 — UCT rollout likelihood calibration gate (2026-12-02)

The persistent UCT rollout sampler now has dependence diagnostics and a depth/reward-model audit. Development results show material finite-budget mean bias at depths 4 and 5; batch-means uncertainty exceeds naive IID uncertainty in all six tested conditions. Some interval hit rates are poor, but only eight sequences per condition were used, so these are descriptive, not formal coverage claims. Small lag-1 autocorrelation or a high approximate ESS does not establish IID validity or unbiasedness. A Gaussian observation variance cannot repair nonzero rollout-policy mean bias.

**Blocking rule:** do not treat Gaussian posterior uncertainty after UCT rollout returns as calibrated and do not promote the stochastic bandit-tree UCT/VOC baseline to canonical G4 acceptance until rollout mean calibration, likelihood calibration, and candidate-ranking stability are established on independent environments and all relevant PST leaves. Required next: decompose transition/reward/policy/adaptation effects; compare persistent UCT against frozen-policy and oracle-continuation controls; broaden exploration-parameter and environment-seed coverage; predefine acceptance criteria before larger runs.


## v6.28 execution update — UCT rollout error decomposition

The v6.27 bias finding is being decomposed before any Gaussian likelihood changes. v6.28 adds exact first-successor value variance, noisy/noiseless privileged oracle continuation controls, and all-frontier-leaf adaptive UCT diagnostics across independent latent environments. The depth-4 adaptive-UCT bias remains materially larger than oracle Monte Carlo error, especially for correlated Gaussian rewards. This is not yet a causal isolation of UCT adaptation: next implement a frozen policy trained on disjoint worlds, compare on held-out worlds under matched stochastic streams, and report policy gap separately from sampling variance. G4 stays OPEN / NOT PASSED; no confirmatory seeds.

## v6.29 — frozen cross-world policy transfer audit (2026-12-02)

A majority state-to-action policy trained from exact optimal-action labels on 64 independent training worlds was evaluated on 16 disjoint held-out worlds per condition. It transferred poorly, especially for correlated Gaussian latent arms (mean absolute bias 0.159 at depth 3 and 0.441 at depth 4), while adaptive UCT was closer to exact Q* (0.022 and 0.050). The policy is a privileged supervised diagnostic, not a practical learner; only one training-policy replicate was run. This negative result suggests that the optimal continuation policy is instance-dependent and cannot be replaced by a single cross-world state map. It does not prove adaptive UCT is calibrated or isolate adaptation causally. Next: same-latent-world training observations with disjoint evaluation RNG streams, freeze policy before evaluation, and compare with persistent UCT and privileged oracle. G4 remains OPEN / NOT PASSED; no confirmatory seeds.

## v6.30 continuation note — frozen-policy information access

The v6.30 same-world diagnostic shows that a fixed policy can approximate the optimal continuation value when trained with 64 noisy direct observations from every arm in the same latent world. This is an information-rich upper diagnostic, not a matched baseline. The next design must constrain training observations and match total information/computation budgets against persistent UCT. Do not infer canonical baseline fidelity or posterior calibration from v6.30.

## v6.31 — budget-matched policy-learning diagnostic

- Added fixed per-candidate noisy-observation budgets for balanced-random and policy-disagreement frozen-policy training; persistent UCT receives the same count of simulations.
- Separated exact policy regret from held-out rollout-mean bias.
- Finding is preliminary: policy-disagreement often improves on balanced allocation in correlated Gaussian settings; UCT-extracted policy has higher regret in those settings under tested conditions. No superiority inference because wall-clock costs differ, UCT policy extraction has a fallback for unvisited states, and only eight worlds/condition were run.
- G4 remains OPEN / NOT PASSED. Next: robust UCT policy extraction and fallback accounting, wall-clock/operation ledger, broader worlds, and separate exploration tuning split.

## v6.32 — UCT policy extraction audit

Explicit fallback reporting and exploration sensitivity were added. The LEFT fallback is not the main cause of high depth-4 correlated-Gaussian extracted-policy regret in the current small audit; exploration setting matters more. Next work must separate parameter tuning from held-out evaluation and compare operation/wall-clock budgets. No gate promotion; G4 OPEN / NOT PASSED.

## v6.33 update — parameter selection discipline

Exploration tuning now uses disjoint tuning and held-out latent environments. The selected coefficient was the lowest tuning-mean-regret option, with a predeclared smaller-coefficient tie break. It matched the lowest held-out grid mean in only one of four conditions, indicating instability on the current small development benchmark. Held-out winners are not substituted post hoc. Next work must use a new independent environment split, add primitive operation/memory/wall-clock accounting, and predefine sample-size and acceptance criteria. This does not resolve UCT rollout bias or Gaussian likelihood calibration; G4 remains OPEN / NOT PASSED.


## v6.34 — fresh-seed replication of frozen UCT exploration parameters

The v6.33 tuning-selected coefficients were frozen and evaluated unchanged on 24 fresh latent environments per condition. They did not attain the lowest mean policy regret on the fresh three-value grid in any of the four conditions. This indicates instability in this small benchmark, not a general theorem. The fresh grid minimum is descriptive only and must not replace the frozen selection. Next development step: predeclare a larger variance-decomposition study (world heterogeneity, finite-budget policy quality, and evaluation noise) before any further parameter selection. G4 remains OPEN / NOT PASSED; no confirmatory seed generation.


## v6.35 — nested UCT policy variance decomposition

The same latent world was held fixed while four independent UCT search streams were run for each coefficient and candidate. This allows a first descriptive split between variation across worlds and within-world search-stream variation. Across 24 worlds/condition, independent streams often extracted different continuation actions (pairwise disagreement 0.255–0.495). Mean policy regret favoured c=2.0 in three of four development cells, but c=sqrt(2) in uncorrelated Uniform depth 4. No retuning was performed and these rankings are not confirmatory. Four replicates per world are too few for precise variance components; zero-clipped between-world estimates must not be interpreted as no heterogeneity. Next: increase within-world replicates and predeclare a hierarchical bootstrap over worlds and streams. G4 remains OPEN / NOT PASSED; rollout mean and Gaussian likelihood calibration unresolved.

## v6.36 update — UCT uncertainty analysis

The v6.35 nested UCT dataset has been reanalysed using a two-stage hierarchical bootstrap (worlds, then search replicates within world). This is a development-only uncertainty analysis, not new independent evidence or a confirmatory comparison. No exploration parameter is selected or changed. The next step is to predeclare a larger nested development design with a precision rationale before collecting additional runs; retain the frozen coefficient grid and all prior evidence.

## v6.37 development update — nested UCT precision

A larger 48-world × 8-search-stream nested diagnostic was run with the v6.35 exploration grid frozen. World-cluster bootstrap intervals show a clearer descriptive separation for c=0.5 versus larger coefficients in correlated-Gaussian cells, while Uniform contrasts remain uncertain. Policy disagreement remains material. This does not select a parameter, establish a causal mechanism, validate Gaussian likelihood assumptions, or satisfy G4. Next work should preserve the frozen grid, serialize policy maps in any follow-up design, and independently review the estimand and budget accounting before any confirmatory preregistration.

## v6.38 update — policy-map observability

The v6.37 nested UCT design has been replayed with identical deterministic seeds, now retaining every extracted policy map. World-cluster bootstrap analyses show heterogeneous positive associations between policy disagreement and exact policy regret, not a universal relationship. Treat as exploratory association only; no causal inference, multiplicity adjustment, independent replication, or coefficient selection. Future analyses must account for common-state coverage and policy-map support. G4 remains OPEN / NOT PASSED.


## v6.39 update — coverage-aware robust association

v6.39 reanalyses the v6.38 deterministic replay using world-level Pearson/Spearman/Kendall association sensitivity and 5,000 world-cluster bootstrap draws. Serialized policy maps have 100% representation coverage because fallback actions are included; actual UCT visitation is slightly below 100% for some depth-4 candidates. v6.38 did not retain per-state visited masks, so visited-only policy disagreement is not identifiable. Associations remain heterogeneous and noncausal. No retuning, no independent replication, and no gate closure. Next: instrument per-state visit masks and counts at source. G4 remains OPEN / NOT PASSED.


## v6.40 update — UCT policy observability

Per-state visited-state masks and visit counts are now serialized for each UCT candidate run. Common-visited disagreement is separated from full-map disagreement and one-sided visitation. This is a deterministic replay of the v6.37 seed design, not independent replication or confirmatory evidence. G4 remains open/not passed; no posterior calibration or canonical UCT fidelity claim follows.

## v6.41 update — within-world run-level association

A deterministic reanalysis of v6.40 policy maps and candidate records computes each UCT run's leave-one-run-out disagreement on commonly visited states and its exact policy regret across four candidate leaves. After subtracting world means, all 12 condition-level Pearson associations are positive (0.365–0.753), with exploratory world-cluster bootstrap intervals above zero. This shows the association is not explained solely by additive between-world difficulty differences in this replay. It remains observational, non-causal, based on the same v6.40 deterministic replay, and limited to eight runs/world without multiplicity adjustment. Next: preregister an independent development replication with more worlds/runs and predeclared search-effort covariates. No coefficient retuning or gate promotion; G4 remains OPEN / NOT PASSED.

## v6.43 — UCT disagreement-association precision planning

Before the next independent development replication, resolve release continuity: the supplied v6.42 ZIP is stale and its reported results are unverified; v6.41 is the last verified checkpoint. The v6.41 pilot-based cluster bootstrap suggests 96 worlds per depth×reward stratum (384 total), eight runs/world/coefficient, for a projected max correlation-CI half-width ≤0.07 across all 12 cells. This is a precision projection only, not formal power or confirmatory design. Preserve the frozen exploration grid and peer-disagreement definition. See `docs/UCT_Precision_Plan_v6_43.md`.

## v6.44 — fresh-seed effort-adjusted UCT replication

The v6.43 precision plan was executed using 96 independent latent worlds per depth×reward-model stratum, 8 search replicates per world/coefficient, and the unchanged exploration grid. A checkpointed runner produced 1,152 atomic units, 36,864 candidate searches/policy maps, 9,216 run bundles, and a unique seed ledger. Within-world regression of exact policy regret on leave-one-run-out common-visited disagreement, tree-node count, and sampling wall-clock time yielded positive disagreement coefficients in all 12 exploratory cells with 2,000-draw world-cluster intervals excluding zero. This is not causal or confirmatory evidence; coverage and simulation-count limitations are explicit in the audit report. No coefficient selected; no gate promoted; full suite NOT VERIFIED. See `docs/UCT_Effort_Adjusted_Independent_Replication_v6_44.md`.

## v6.46 update — metric and inference internal review

The v6.44 leave-one-run-out disagreement score was exactly reconstructed from all hashed policy-map checkpoints. A strict all-eight-run common-state-support sensitivity produced positive within-world associations in all 12 development cells, with maximum absolute coefficient shift 0.0002763. This indicates pair-specific overlap sets do not materially drive the association in this benchmark, but the score remains peer-relative policy outlier-ness, not temporal instability or a causal mechanism. v6.45 maxT terminology was clarified as a fixed-bootstrap-SD max-standardized-deviation procedure, not fully re-studentized bootstrap-t. No gate changes; external human statistical review remains outstanding. See `docs/UCT_Metric_and_Inference_Internal_Review_v6_46.md`.


## v6.47 update — oracle action-quality diagnostic (2 December 2026)

The v6.44 development checkpoints now support exact oracle action-mismatch labels derived from latent arm means. The visited-state mismatch metric is positively associated with peer disagreement within worlds across all 12 exploratory cells. A separate occupancy-weighted local Bellman-gap sum exactly reconstructs the stored frozen-policy regret (max absolute error 8.33e-16). This is a benchmark-specific structural identity and validation, not a new algorithmic contribution or causal result. The oracle is privileged. v6.45–v6.47 are secondary analyses of v6.44, not independent replications. Do not tune or promote gates from these analyses. Next priority: independent external review and preregistered fresh-seed confirmation; for causal claims, randomize a search intervention.

## v6.48 — incremental predictive value on held-out worlds

A five-fold grouped-by-world cross-validation reanalysis of the verified v6.44 dataset compared a baseline OLS model (tree-node count, sampling time, visited-state coverage) with the same model plus peer disagreement. Outcome was oracle visited-state action mismatch. Adding disagreement reduced held-out RMSE in all 12 depth × reward × exploration cells; paired world-cluster bootstrap intervals were positive in all 12 exploratory cell-wise comparisons. Mean relative RMSE reduction was 38.12% in correlated Gaussian and 8.65% in Uniform cells. This is not a fresh replication: all folds reuse the same 96 worlds per stratum. The outcome uses privileged oracle labels; predictor and outcome both derive from policy maps; action-value gaps were not available; intervals are unadjusted; no causal/deployment utility claim follows. See `docs/UCT_Disagreement_Incremental_Predictive_Value_v6_48.md`. Next: independent external statistical review and preregistered fresh-seed replication with a deployment-available outcome. No gate promotion; G4 remains OPEN / NOT PASSED.


## v6.49 — non-oracle realized-return external-outcome diagnostic (3 December 2026)

A development-only construct-validity audit evaluated the frozen v6.44 UCT policy maps on independent evaluation RNG streams and used mean sampled terminal reward across the four candidate state-action leaves as the outcome. It reused the v6.44 latent worlds and search policies; it is not an independent world replication. Across 9,216 run-level records and 12 fixed conditions, five-fold grouped-by-world OLS produced an equal-weighted macro-average relative RMSE reduction of 1.12% after adding peer disagreement (exploratory paired stratified world-cluster 95% interval 0.32%–1.95%, conditional on fitted CV models). Point improvements occurred in 9/12 cells, but effects were heterogeneous and cell-level intervals were mixed.

The audit used 512 independent evaluation episodes per candidate policy (18,874,368 total policy-evaluation episodes), with 1,536 domain-separated evaluation RNG streams and zero overlap with the v6.44 search-seed ledger. Uniform-cell evaluation Monte Carlo error remained non-negligible. The disagreement predictor still requires eight UCT runs; the cost of obtaining all peer runs was not charged. The outcome equally averages four candidate leaves and is not a single deployed decision. Bootstrap intervals do not refit fold models; the macro aggregate was not preregistered. No causal, deployment, canonical-UCT, or AETHER-superiority claim follows.

New source, tests, raw JSON and report are in `src/aether_v6/uct_policy_evaluation.py`, `experiments/uct_realized_return_external_outcome_v649.py`, `tests/test_uct_policy_evaluation_v649.py`, `results/dev/uct_realized_return_external_outcome_v6_49.json`, and `docs/UCT_Realized_Return_External_Outcome_Audit_v6_49.md`. Relevant UCT regression tests: 38 passed; compileall passed; full integrated suite NOT VERIFIED. No new UCT searches, confirmatory seeds, or gate promotions. G0 remains outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen.

**Next:** independent statistical review; resolve candidate-leaf outcome aggregation, measurement-error precision, eight-run diagnostic cost, bootstrap/training uncertainty, and a fresh-world development/locked-test split before any confirmatory protocol or seeds.


## v6.52 — Protocol engineering and statistical validation (2026-12-03)

Added tested reusable primitives for deterministic source-world grouped folds, row-level fold labels, source-world cluster bootstrap sampling, paired episode-ID bootstrap resampling, and explicit compute-cost record validation. These primitives address implementable portions of v6.51 RT-01, RT-02, RT-04, and RT-07, but are not yet integrated into a full confirmatory pipeline. v6.49 episode-level rewards were not retained, so paired episode resampling cannot be retroactively applied. Independent human review remains outstanding; no new experimental worlds, UCT searches, evaluation episodes, or confirmatory seeds were generated. No gate promotion.

## v6.60 canonical-baseline fidelity amendment — 3 December 2026

The v6.60 audit consolidates comparator coverage by role and explicitly prohibits a universal leaderboard across information-acquisition, computation-selection and Bayes-adaptive planning actions. Current implementations are restricted specializations or partial source-aligned implementations; the audit matrix identifies their exact scopes and remaining gaps. Generic finite-MDP UCT and hierarchical-UCB remain diagnostic only, KG remains a one-step policy, and no baseline paper-scale matched-budget suite is accepted as complete. The high-precision IDS reference now enforces its documented 2–5 arm and Beta-shape >= 0.5 supported domain. No gate is promoted; G4 remains OPEN / NOT PASSED.

## v6.62 — BMPS paper-grid and exact-reference audit (2026-12-03)

The Callaway et al. Section 4.2 source contract is now represented in a non-executing grid preflight: k=2..5, h=25 total metalevel actions (24 maximum computations), cost range 1e-4..1e-1, 10×1,000 training episodes, five candidates × 5,000 selection episodes, and 2,000 test episodes per condition. The paper prose gives a cost range but not an exact discrete cost vector; a seven-point log-spaced proposal is explicitly marked as a proposed grid, not source-exact. The published comparator set includes DQN, which is absent from the active package. The current GP/EI BO internals and 3,000 posterior draws per feature call are implementation choices, not verified author settings. Exact-DP count-state upper bounds at k=2..5 and 24 computations are 20,475; 593,775; 10,518,300; and 131,128,140, so full-grid reference feasibility is not established. Added fail-closed BMPS numerical validation and within-partition seed uniqueness checks. Focused BMPS regressions: 34 passed; full integrated suite NOT VERIFIED. No paper-scale BMPS, DQN, DP sweep, new benchmark seeds or confirmatory runs. G4 remains OPEN / NOT PASSED.

## v6.63 amendment — DQN comparator and exact-DP feasibility

The BMPS comparator suite now includes a transparent vanilla DQN implementation variant for the Callaway Bernoulli metalevel MDP. The source paper reports 5,000,000 training steps, but the main text does not specify sufficient DQN architecture/replay/optimizer details for exact source-code replication. v6.63's hyperparameters are therefore declared implementation choices; its single small 5,000-step smoke is development-only. The exact-DP reference was measured only on bounded k=2..5, h=4/6/8 instances; no h=25 feasibility claim follows. Exact paper cost levels, DQN source parity, full training, and matched resource budgets remain open. No gate promotion or confirmatory runs.


## v6.64 source-fidelity and resource-accounting amendment — 3 December 2026

The BMPS paper-grid source audit remains limited to the inspected Callaway et al. (2018) UAI paper text. It confirms k=2..5, 25 total metalevel actions (24 computations), lambda range 1e-4..1e-1, BMPS 10 x 1,000 training episodes, five shortlisted weight vectors with 5,000 additional evaluation episodes (per-candidate versus total interpretation not explicit in the inspected prose), DQN 5,000,000 training steps, and 2,000 test episodes per condition. The exact discrete lambda vector and exact DQN network/optimizer/replay/exploration settings remain unresolved. v6.63's DQN is a transparent variant, not author-code reproduction.

The DQN evaluator now additionally reports the source-defined variance-reduced metalevel score (maximum posterior mean less accumulated computation cost), while preserving the legacy latent selected-arm-value score as a secondary diagnostic. A strict vector resource ledger now requires common test seed blocks, test episode counts, hardware/software fingerprints, declared caps, and explicit equal-simulation/equal-wallclock/joint-cap panels. Missing measurements cannot be interpreted as zero; unlike resource units are not collapsed into a fabricated scalar.

No paper-scale DQN/BMPS training, exact-DP horizon-25 sweep, confirmatory seed generation or confirmatory run was performed. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.


## v6.65 — BMPS formula-fidelity and numerical-reference audit (2026-12-03)

- Audited the active independent Beta-Bernoulli multi-option BMPS implementation against Callaway et al. (2018), Sections 3 and 4.2. The VOI1, global VPI, one-hot computation-specific VPI-sub, linear VOC, simplex/cost-weight constraints, direct policy-search objective, and positive-score/STOP rule are formula-aligned in this benchmark scope. This is not a general-domain BMPS or author-code reproduction claim.
- Added independent deterministic quadrature checks for two-arm global VPI and per-arm VPI-sub, Monte Carlo standard-error comparisons, a three-arm one-hot relevance check, simplex-boundary checks, and deterministic feature-MC reproducibility. BMPS focused regressions: 40 passed; one existing sklearn GP noise-level convergence warning. Full integrated suite NOT RUN / NOT VERIFIED.
- GP kernel, EI acquisition settings, initial BO design, posterior MC sample count, and candidate pool remain implementation choices because they are not specified in the inspected main text. The 5,000 selection-episode per-candidate versus pooled-total interpretation remains unresolved. Exact discrete cost vector remains unresolved.
- No paper-scale BMPS protocol, DQN training, h=25 DP sweep, matched-resource benchmark, confirmatory seed, or confirmatory experiment was run. No gate promotion. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.


## v6.66 — BMPS execution and resource-parity preflight (2026-12-03)

- Corrected protocol representation: the source's 5,000 shortlist-episode wording remains ambiguous. Both 5,000-per-candidate (25,000 candidate-evaluations) and 5,000-pooled-total/equal-allocation (1,000 per candidate) are explicit declared variants; neither is labelled source-resolved.
- Named the current GP/EI settings as a reproducible AETHER implementation variant, not author settings. The seven-point log cost grid remains proposed and non-frozen.
- Added exact test-seed-manifest and evaluation-world-manifest SHA-256 parity requirements to matched-resource auditing; missing data blocks eligibility.
- Non-executing workload bracket: 28 conditions; 1,036,000 nominal episodes under per-candidate interpretation versus 476,000 under pooled-total interpretation.
- Targeted tests only. No paper-scale/confirmatory runs, no gate promotion. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. Full integrated suite NOT RUN / NOT VERIFIED.

### v6.66 clarification to the v6.62 shortlist wording

The earlier v6.62 shorthand “five candidates × 5,000 selection episodes” is an operational per-candidate interpretation, not an unambiguous source fact. v6.66 preserves both candidate interpretations: 5,000 per candidate (25,000 total candidate-episode evaluations) and 5,000 pooled total with equal allocation (1,000 per candidate). The source ambiguity remains unresolved pending independent review.

## v6.67 — BMPS horizon-25 exact-DP feasibility audit (2026-12-03)

Derived the exact reachable count-state cardinality for k independent Bernoulli arms and n maximum computation outcomes as C(n+2k,2k). For h=25 (24 computations), the state counts for k=2..5 are 20,475; 593,775; 10,518,300; and 131,128,140. A single-point linear extrapolation from the retained k=5,h=8 development probe suggests roughly 24.08 GB Python-traced allocation and 1,595.6 seconds at k=5,h=25; these are heuristic extrapolations, not measurements or guarantees, and tracemalloc is not process peak RSS. Do not schedule the current recursive Python lru_cache solver at k=5,h=25 without a separately approved resource budget or a re-engineered exact solver. This is not a claim that exact DP is mathematically impossible. New tests: 26 passed across feasibility, retained DP probe, execution preflight and resource-accounting suites; full integrated suite NOT RUN / NOT VERIFIED. No h=25 DP, paper-scale or confirmatory experiment; no gate promotion. See `docs/review/AETHER_v6_67_BMPS_Horizon25_Exact_DP_Feasibility_Audit.md`.

## v6.68 baseline execution instrumentation amendment — 3 December 2026

Added method-specific development adapters for bandit policies (greedy, Thompson, KG, IDS/V-IDS), BMPS multi-option decision/episode, exact DP and the explicit DQN variant. Adapters emit the v6.64 vector resource record, including posterior scalar Beta variates, inference actions, training steps/episodes, actual DP memoized states, wall/CPU time, and caller-supplied seed/world manifest identities. Peak RSS/GPU memory remain missing pending isolated measurement. BO/tuning workload instrumentation remains incomplete. Synthetic adapter tests do not prove canonical fidelity or matched resource parity. No gate promotion or confirmatory run.

## v6.69 — isolated resource and BMPS tuning instrumentation (2026-12-03)

Added a fresh-worker subprocess harness that measures direct-child wall time, POSIX child CPU time and OS-reported peak RSS, with stdout/stderr retention and explicit timeout status. This is not container-wide accounting; detached descendants are not guaranteed to be included and GPU memory remains unmeasured. Added BMPS BO tuning instrumentation for objective vectors, development episodes, posterior feature variates and computation/STOP decisions, plus budget-protocol accounting that separates BO training, shortlist validation and held-out test episodes. The protocol's GP/orchestration time is a residual after episode-evaluation time, not a GP-only profile. BMPS wrappers temporarily patch module-global episode runners under a process-local lock and are not safe for concurrent same-process threaded use. Targeted tests: 43 passed; full integrated suite NOT RUN / NOT VERIFIED. No paper-scale BMPS, DQN 5M-step training, h=25 DP sweep, matched-resource benchmark, confirmatory seeds/runs, or gate promotion. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. See `docs/review/AETHER_v6_69_Isolated_Resources_and_BMPS_Tuning_Instrumentation.md`.


## v6.70 instrumentation update (2026-12-03)
Optional sampled process-tree RSS and NVML GPU memory, native VOC/BAMCP/UCT counters, and synthetic parity preflight added. This is instrumentation/preflight only; it does not promote gates or authorize confirmatory experiments. See `docs/review/AETHER_v6_70_GPU_Sampling_Native_Search_Units_and_Parity_Preflight.md`.


## v6.70 — resource sampling and native search-unit amendment (2026-12-03)
Added optional sampled process-tree RSS and NVML GPU allocation measurements, plus distinct native counters for VOC computations and BAMCP/UCT search simulations and expanded nodes. Unlike units remain separate; missing GPU data is null. Synthetic parity preflight is an eligibility check only. Targeted tests: 66 passed; full suite NOT RUN / NOT VERIFIED. No benchmark-scale or confirmatory runs; no gate promotion. See `docs/review/AETHER_v6_70_Resource_Measurement_Contract.json`.

## v6.71 — adversarial baseline resource-contract audit (2026-12-03)

A synthetic adversarial check found a false-eligibility path in the v6.70 comparison preflight: callers could label VOC records with `search_simulations` and pass presence-based checks, despite VOC's native counter being selected leaf computations. Equal-wall-clock panels may retain heterogeneous native counters, but equal-simulation and joint-cap panels must enforce a common machine-readable native unit. v6.72 is tasked with adding a validated native-work unit/count pair and unit-aware preflight. This is a contract audit only; no real runs, seeds or gate changes.

## v6.72 — native-unit-enforced resource parity contract (2026-12-03)

Following the v6.71 adversarial finding, resource records now pair native work-unit labels with native counts and enforce the known VOC/BAMCP/finite-horizon UCT adapter identities. Equal-wallclock comparisons can retain heterogeneous native counters but cannot require one method-specific counter field across different units. Equal-simulation and joint-cap comparisons require a common declared native unit and explicit shared native-work cap. Targeted resource/instrumentation tests: 41 passed; full integrated suite NOT RUN / NOT VERIFIED. No experiments, confirmatory seeds or gate promotions. See `docs/review/AETHER_v6_72_Native_Unit_Enforced_Resource_Parity_Contract.md`.


## v6.73 — remaining baseline native-workload audit (2026-12-03)
Audited greedy, Thompson, IDS/V-IDS, KG, BMPS, exact DP, DQN variants, VOC, BAMCP, UCT, and BMPS tuning/protocol instrumentation. Found that the generic adapter helper treated unobserved counters as zero and several methods lacked native-work identities. Audit only; see `docs/review/AETHER_v6_73_Remaining_Baseline_Native_Workload_Audit.md`.

## v6.74 — native instrumentation and adversarial parity tests (2026-12-03)
Changed unobserved generic counters to `None`; added identity-bound native units for bandit, BMPS, exact-DP, and DQN adapters; preserved distinct native units across method families. See `docs/review/AETHER_v6_74_Native_Instrumentation_and_Adversarial_Parity.md`. Targeted validation only; no research gate promotion or experiment authorization.

## v6.75 — end-to-end resource harness adversarial audit (2026-12-03)

Audited isolated-command phase labels, BMPS training/validation/test timings, timeout descendant cleanup, CPU/RSS/GPU measurement provenance, phase aggregation, and native-counter cap enforcement. Findings are documented in `docs/review/AETHER_v6_75_End_to_End_Resource_Harness_Adversarial_Audit.md`. Audit-only; no source implementation changes, no experiment execution, and no gate promotion.

## v6.76 — phase-aware resource accounting implementation (2026-12-03)

Added explicit phase-labelled isolated measurement, distinct validation/test durations, POSIX process-group timeout cleanup, measurement-source provenance, strict phase-record aggregation with independently measured pipeline wall time, and full native-counter cap guarding across heterogeneous native units. BMPS training/validation/test/tuning durations remain separate. Focused resource suite: 53 passed across six modules; compileall passed; AST 161 Python files passed; JSON 1,257 files passed. Full integrated suite NOT RUN / NOT VERIFIED. No benchmark-scale or confirmatory runs and no gate promotion.


## v6.77 — comparator pipeline coverage audit (2026-12-03)

Source-level audit found that 33 active experiment scripts do not directly import the resource instrumentation modules. Existing adapters cover individual decisions/searches or selected phases, not complete per-comparator orchestration. The phase aggregator did not enforce required phase coverage or chronology/overlap; DQN training duration was mislabeled as inference. BMPS protocol instrumentation remains a dedicated global-patching wrapper with a serial-use assumption. See `docs/review/AETHER_v6_77_Comparator_Pipeline_Coverage_Audit.md`. Audit only; no benchmark execution or gate promotion.

## v6.78 — fail-closed pipeline assembly (2026-12-03)

Added `pipeline_assembly_v678.py` with a sequential `PipelineRecorder` and fail-closed pipeline assembly. It requires declared phases, checks phase intervals against recorded durations, rejects overlap and incomplete provenance, uses independently measured whole-pipeline wall time, and reports unallocated wall residual separately. Native-work aggregation can preserve a method's native unit when measured in one declared phase. The DQN training adapter now records training time under `training_seconds`. Focused resource/instrumentation suite: 62 passed; compileall passed; AST 163 Python files and JSON 1,258 files parsed. Full integrated suite timed out after approximately 64% progress at 300 seconds and is NOT VERIFIED. The recorder is not yet wired into the 33 experiment scripts; end-to-end comparator accounting remains outstanding. No new seeds, benchmark-scale or confirmatory runs, and no gate promotion. See `docs/review/AETHER_v6_78_Fail_Closed_Pipeline_Assembly_Implementation.md`.

## v6.79 — comparator execution-boundary audit (2026-12-03)

Clarified that the 33 top-level experiment scripts are diagnostic, audit, calibration and reanalysis scripts, not 33 canonical benchmark launchers. Actual comparator operations are distributed across the bandit, VOC, BAMCP/UCT, BMPS and DQN modules, with only call-level or selected-protocol instrumentation. The v6.78 recorder also needed a post-call counter-extraction interface for returned native counters. No experiment, seed or gate changes. See `docs/review/AETHER_v6_79_Comparator_Execution_Boundary_Audit.md`.

## v6.80 — canonical callback-based comparator pipeline runner (2026-12-03)

Added `comparator_pipeline_v680.py` with ordered phase callbacks, result-derived metric extraction, explicit family-supplied phase plans, sequential wall/CPU measurement, independent end-to-end wall time, and fail-closed assembly. Repeated counters require explicit additive treatment; unknown resources remain null; exceptions do not produce a successful partial record. A real bandit-greedy action call was exercised through the runner. Focused resource/pipeline tests: 74 passed; compileall passed; AST 165 Python files and JSON 1,259 files parsed. Full integrated suite timed out after 600 seconds at ~47% progress and is NOT VERIFIED. This is orchestration infrastructure, not evidence of resource parity: production per-family benchmark integration remains outstanding. No benchmark-scale or confirmatory runs, no new seeds, and no gate promotion. See `docs/review/AETHER_v6_80_Canonical_Comparator_Pipeline_Runner.md` and `STATE_v6_80_CONTINUATION.md`.


## v6.81 — comparator-family integration audit (2026-12-04)

Audited actual execution APIs and native-work contracts for Bayesian bandits, VOC, BAMCP/UCT, BMPS, exact DP and DQN. Confirmed that family-specific full-pipeline adapters remained outstanding; BMPS's module-global instrumentation retains a serial-use constraint; and the v6.78 assembly duration check mishandled repeated phase names. Selected the Bayesian bandit episode family as the first integration target because its legacy episode runner provides an exact semantic-equivalence reference. Audit only; see `docs/review/AETHER_v6_81_Comparator_Family_Integration_Audit.md`.

## v6.82 — first end-to-end comparator-family integration (2026-12-04)

Added `bandit_pipeline_v681_v682.py` integrating greedy, Thompson, KG, IDS and V-IDS episodes through the canonical v6.80 runner. The adapter records setup, repeated inference/environment phases, scoring and test completion; binds seed and realized-world manifests; and preserves method-specific native-work units. Fixed repeated-phase aggregation in `pipeline_assembly_v678.py` by summing aggregate phase totals once per distinct phase type while retaining interval-level overlap checks. New family tests: 7 passed; combined focused suite: 60 passed; compileall exit 0; AST 167 files and JSON 1,260 files parsed. Isolated resource harness suite exceeded 55 seconds and is not counted; full integrated suite NOT RUN / NOT VERIFIED. No benchmark-scale/confirmatory runs, new seeds, tuning, or gate promotions. See `docs/review/AETHER_v6_82_Bandit_Family_End_to_End_Integration.md`.


## v6.83–v6.86 — VOC integration and conditional phase hardening (2026-12-04)

Integrated static/dynamic Gaussian-tree VOC through the canonical comparator runner. Added conditional phase execution so early-stopped phases are omitted rather than recorded as no-op time. The adapter is checked against the legacy VOC episode on development fixtures. See `docs/review/AETHER_v6_83_v6_86_VOC_Integration_and_Pipeline_Hardening.md`. No scientific gate or confirmatory status changed.


## v6.87–v6.89 — BAMCP/UCT audit, correctness repair and search-call integration (2026-12-04)

Audited Arena root-sampled BAMCP, delayed Chain Arena BAMCP, generic finite-horizon UCT and PersistentUCT. Repaired duplicate transition-reward backup on newly expanded UCT children in both stateless and persistent implementations. Hardened input/terminal validation. Added phase-aware search-call adapters for BAMCP Arena, BAMCP Chain and generic finite-horizon UCT. These adapters do not represent completed evaluation episodes or establish resource parity. See the three v6.87–v6.89 review reports. No scientific gate or confirmatory status changed.

## v6.90 — BMPS protocol provenance and accounting audit (2026-12-04)

Bound BMPS protocol seed and generated held-out test seed manifest to the execution context; hardened original-value integer validation and episode computation counter validation; clarified residual tuning/orchestration timing. Focused BMPS/pipeline suite: 54 passed, one existing sklearn GP convergence warning. The BMPS adapter is not yet wired as authentic phase callbacks through the v6.80 common runner; global-patching serial-use limitation remains. No benchmark-scale or confirmatory run, no tuning campaign, and no gate promotion. See `docs/review/AETHER_v6_90_BMPS_Protocol_Provenance_Audit.md`.

## v6.91 — BMPS full-protocol integration (2026-12-04)

The BMPS budget-separated protocol now exposes injected episode and phase hooks and is instrumented through the canonical v6.80 pipeline recorder. Authentic tuning, training, shortlist-validation and held-out test phases are captured; global monkey-patching is no longer required by the new adapter. This is development-level instrumentation only. The shortlist budget interpretation remains a declared variant; no confirmatory run, resource-parity claim, or gate promotion follows. See `docs/review/AETHER_v6_91_BMPS_Hook_Based_Pipeline_Integration.md`.


## v6.92–v6.93 execution update — Exact-DP and DQN pipeline integration (2026-12-04)

Exact Bernoulli metalevel DP now supports an optional fail-closed memoized-state cap and reports cache hit/miss diagnostics. Its comparator adapter measures one solver call and explicitly does not label solver states as environment episodes or inference actions. The explicit DQN variant now has common-pipeline training and held-out evaluation phases, with training environment steps and test inference decisions kept as distinct units. DQN context binds its training seed and evaluation RNG recipe manifest; validation and global CPU PyTorch RNG isolation were hardened. Selected suite: 167 passed, one existing sklearn GP convergence warning. Compileall passed; AST 175 files and JSON 1,266 files parsed. Full integrated suite NOT RUN / NOT VERIFIED; previous isolated resource-harness timeout remains NOT VERIFIED. Exact-DP horizon-25 feasibility remains unmeasured; DQN is not author-code reproduction; setup/checkpoint serialization and peak RSS/GPU remain outside measured phases. No benchmark-scale or confirmatory runs, tuning campaign, or gate promotion. All gates remain unchanged. See `docs/review/AETHER_v6_92_v6_93_ExactDP_DQN_Audit_and_Pipeline_Integration.md`.


## v6.94–v6.96 software correctness addendum (2026-12-04)

The Exact-DP state cap now reserves active recursive frames before expansion, the solver exposes its root optimal action (compute an arm or STOP), and small cases are checked against an independent recursive oracle. The DQN implementation now supports schema-v2 resumable in-memory checkpoints including optimizer/replay/RNG/in-flight episode state; CPU split-run continuation was regression-tested. These changes strengthen software correctness and auditability only. They do not establish horizon-25 DP feasibility, author-code DQN reproduction, cross-device/GPU deterministic continuation, process-tree resource parity, matched-budget scientific performance, or any gate. See `docs/review/AETHER_v6_94_v6_96_ExactDP_DQN_Continuation_Audit.md`.


## v6.97–v6.99 implementation and resource-fairness addendum (2026-12-04)

DQN schema-v2 checkpoints now support atomic disk persistence and trusted-file restore; CPU disk continuation was checked against uninterrupted execution. Isolated resource harness timing inputs reject nonfinite values. Resource records carry CPU/RSS/GPU measurement-method provenance, and matched-comparison preflight rejects missing or mismatched measurement scopes when those fields are required. These are software and measurement-contract improvements only. Full integrated tests remain NOT VERIFIED; process-tree CPU, cross-device/GPU bitwise DQN continuation, and complete per-family isolated measurement remain open. No confirmatory run or gate promotion. See `CURRENT_STATUS_v6_99.md` and `docs/review/AETHER_v6_97_v6_99_DQN_Persistence_and_Resource_Fairness.md`.

## Engineering checkpoint note — v7.02 (2026-12-04)

The v7.00–v7.02 development batch adds sampled process-tree CPU measurement provenance and a reusable sequential isolated lifecycle runner. This does not promote any scientific gate or establish comparator-wide isolation: individual adapters still require migration and direct-vs-isolated parity verification. Full-suite status remains NOT VERIFIED. Details are in `docs/review/AETHER_v7_00_v7_02_Isolated_Execution_and_Resource_Fairness.md`.


## v7.03–v7.05 isolated comparator and DQN lifecycle addendum (2026-12-04)

Added `run_isolated_comparator`, a POSIX-fork wrapper for a complete existing comparator adapter call. It preserves returned output, native work unit/count and adapter phase counters/timings, and attaches outer wall time plus sampled process-tree CPU/RSS/GPU measurements with provenance. It is deliberately a whole-adapter boundary, not per-phase process isolation. Added optional DQN checkpoint load/save phases: load is accounted under setup and save under logging. The wrapper has synthetic direct-vs-isolated, failure and timeout regression tests; DQN checkpoint I/O phase tests pass. Existing comparator families are **not yet individually migrated** and lack per-family isolated parity fixtures; see the migration matrix in the v7.05 report. Full-suite partitions 1, 2 and 4 timed out at 180 seconds; partition 3 passed 133 tests. Full suite remains NOT VERIFIED. Fork emits a Python multithreaded-process warning and is not yet qualified for GPU/multithreaded production workloads. No experiments, confirmatory runs, tuning or gate promotions.

## v7.09–v7.11 infrastructure amendment (2026-12-04)

All registered comparator families now have direct-versus-spawn parity coverage on development fixtures, including a serializable CPU DQN worker. See `docs/AETHER_v7_09_v7_11_Master_Plan_Amendment.md` and the detailed audit under `docs/review/`. This does not establish cross-method objective/resource parity; native work units remain heterogeneous. Full software suite: 545 passed, 4 warnings. Corrected v7.08.1 is the preservation baseline; future archives must preserve historical Git metadata and all prior non-cache paths. G0–G6 remain unchanged; no confirmatory runs, new confirmatory seeds, tuning, or gate promotion.

## Engineering amendment — v7.12–v7.14

See `docs/AETHER_v7_12_v7_14_Master_Plan_Amendment.md`. Worker-result integrity, lifecycle scope transparency and pairwise eligibility preflight are now implemented. These do not change the scientific hypotheses, confirmatory protocol, or G0–G6 criteria.
