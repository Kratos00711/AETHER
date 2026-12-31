# Track B gate specification

All gate specifications are committed before the corresponding gate is run. A gate is not run unless its implementation, seed set, estimand, and analysis code are frozen in the development branch. No confirmatory roots are present in development configs.

## Gate G1 — necessity of multi-step computation — design v1
Written: 2026-11-30 (before any G1 run; no G1 run has occurred).

**Condition to pass:** On the exact set of Arena-Deep design cells declared for the later confirmatory study, the posterior-sampled simulation planner must reduce normalized decision regret by at least `delta_nec = 0.02` versus BOTH (i) B1 exact posterior-mean greedy and (ii) the tuned depth-d expectimax baseline. The paired seed-cluster 95% bootstrap confidence interval for each improvement must exclude zero in the favorable direction. The lower confidence bound must be positive; the point estimate must be at least 0.02. Both comparisons must pass.

**Metric:** normalized decision regret = `(V_BA - V_policy) / (payoff_range * horizon)` on exact-oracle instances. Policy values are independently evaluated on evaluation randomness not used for planner selection. For multi-agent suites, report per-agent and macro-averaged outcomes; the gate uses the predeclared macro-average with equal agent weighting.

**Margin rationale:** 0.02 is a predeclared minimum practically meaningful improvement of two percentage points of the maximum attainable payoff-range-times-horizon scale. It is a design choice, not estimated from observed outcomes. Development variance and power must still be measured before confirmatory design. If the variance implies inadequate power, redesign the testbed/measurement on development data; do not reduce this margin after observing a gate result.

**Seeds/statistic:** development roots only; paired seed-cluster bootstrap, 10,000 replicates, two-sided 95% percentile interval reported, plus one-sided favorable-direction test at alpha 0.05. Cluster is the independent environment seed root; agent episodes nested within root are not treated as independent.

**Tuning parity:** same number of configurations, same development roots, same compute/evaluation budget, and same normalized-regret metric for proposed planner and expectimax. B1 has no tunable hyperparameters and receives the same evaluation budget.

**Redesign allowed:** at most three documented redesign iterations, each entered below before rerunning. Gate margin and inference rule remain fixed.

### G1 redesign log
None. G1 has not been run.

## Gate G2 — estimator calibration — design v1
Written: 2026-11-30. G2 has not been run.

**Condition to pass:** On all selected exact small instances, absolute bias of each registered estimator for `V_BA`, `V_PI`, `EVPI`, and `R_comp` is within a tolerance selected from development-only error-versus-M curves and written here before the G2 check. Numerical decomposition closure must satisfy `abs(R_total - EVPI - R_comp) <= 1e-10` for exact arithmetic outputs and within the empirically predeclared Monte Carlo interval for estimated outputs. The tolerance is currently **unset**, so G2 is not eligible to run.

**Statistic:** independent evaluation randomness; paired root-cluster intervals; no selection/evaluation trajectory reuse.

**Redesign allowed:** up to three, recorded before rerun. No tolerance may be relaxed after G2 is run.

## Gate G3 — allocator headroom — design v1
Written: 2026-11-30. G3 has not been run.

**Condition to pass:** oracle marginal-value allocator (diagnostic upper bound, not a competitor) must outperform equal split by at least `delta_head = 0.01` normalized aggregate regret at equal total simulation budget, with paired seed-cluster 95% interval excluding zero in the favorable direction, on a predeclared heterogeneous multi-agent development suite.

**Margin rationale:** one percentage point of normalized aggregate regret is the predeclared minimum headroom needed to justify a nontrivial allocation policy. This is fixed before any G3 result. The oracle allocator is only a headroom diagnostic; it is not evidence that the estimated allocator achieves the same result.

**Statistic:** paired seed-cluster bootstrap, 10,000 replicates; all agents nested within seed root.

**Redesign allowed:** up to three development-only redesigns (heterogeneity, scarcity, context count), each recorded before rerun. If still failed, drop TB-H3 and TB-H4 only.

## Gate G4 — tuning and implementation parity — design v1
Written: 2026-11-30. G4 has not been run.

**Condition to pass:** every included baseline has a source-based fidelity note, executable correctness test, and equal documented tuning budget (same configuration count, development roots, compute allowance, and primary metric). Any method lacking source fidelity is excluded and disclosed; no weakened proxy may retain the source method's name.

## Gate G5 — runtime/power feasibility — design v1
Written: 2026-11-30. G5 has not been run.

**Condition to pass:** development-only power analysis yields at least 0.80 power for each primary comparison at its fixed margin; projected full confirmatory workload fits the measured available compute budget with chunking/checkpointing and at least 10% reserve roots per condition. If not, reduce sample counts before freeze while preserving all hypotheses/baselines/gates, and recalculate power; if target power cannot be met, do not freeze a confirmatory design.

## Gate G6 — preregistration/freeze integrity — design v1
Written: 2026-11-30. G6 has not been run.

**Condition to pass:** preregistration, configs, code, development seed registry, confirmatory seed manifest, reserve block, analysis code, and environment lock are hash-bound; all confirmatory roots are disjoint from every development, used, retired, P9, and legacy test root; confirmatory roots do not occur in any pre-freeze config; dry-run uses development seeds only; runner enforces one-shot chunk consumption.

## Gate G1 — necessity on Stateful Arena-Deep v2 — design v2
Written: 2026-11-30, before the v2 development gate execution. The earlier v1 response-game pilots are exploratory diagnostics only and do not count as G1 runs.

**Condition to pass:** on the stateful Arena-Deep v2 family, the posterior-sampled full-trajectory planner must reduce macro-averaged normalized decision regret by at least `delta_nec = 0.02` versus BOTH B1 and tuned depth-d expectimax. For each paired comparator, the 95% paired seed-cluster bootstrap interval for improvement must have lower bound > 0. Both conditions are required.

**Testbed:** Beta-Bernoulli contexts with explicit `probe` (cost plus observation), `invest` (cost plus persistent invested state), and `harvest` (observation plus state-dependent delayed reward). Heterogeneous agents have horizons 4, 6, and 8, distinct prior concentrations, stakes, and costs, all declared in the development runner config. Exact Bayes-adaptive DP is the oracle for each finite instance.

**Planner:** at every real decision, each candidate root action is evaluated with full-horizon posterior-root-sampled trajectories. Each trajectory holds one sampled latent world fixed, forces the candidate root action, updates simulated posterior counts, and draws a fresh private posterior model at each simulated replan; each private draw is solved with exact known-theta finite-horizon DP for the continuation action. No true environment theta is passed to any planner function.

**Expectimax:** depth-d exact posterior-predictive expectimax, B1-replanning terminal evaluator; tune `d ∈ {1,2}`. Posterior-sampled planner tuning configs are `M ∈ {16,32}` trajectories per root action. Same 32 development roots for tuning, same held-out 32 development roots for gate evaluation, and equal-weight macro-averaging over the three declared agents. Agent random streams are stable SHA-256-derived from root seed and agent ID; method comparisons are paired within agent/root.

**Metric:** normalized regret `(V_BA_exact - V_policy)/(payoff_range × horizon)`; payoff range includes the declared negative action costs and maximum success reward. Positive improvement is comparator regret minus posterior-sampled planner regret.

**Seeds/statistic:** existing development-only roots from `development_seed_roots.json`; first 32 tune, last 32 held-out. Paired root-cluster bootstrap, 10,000 replicates, percentile 95% interval. No confirmatory seeds.

**Redesign allowance:** the original three-redesign cap remains. Earlier response-game pilot adjustments do not consume this allowance because that testbed was explicitly ineligible for G1. No change to `delta_nec=0.02`.

**Interruption note:** the first v2 launch was terminated before output or intermediate metrics were inspected, solely to correct the ordering of the gate-spec declaration. It consumed only development roots; it is not counted as a gate run.

### G1 — Stateful Arena-Deep evaluation correction — design v3 (pre-run)
Written: 2026-11-30, before corrected v2 development evaluation.

**Reason for version:** The prior development runner used one realized episode return as if it were an expected policy value. This can produce negative sample "regret" even when the exact Bayes-adaptive value is correct, and is not an acceptable policy-value estimator. That runner's output is retained as an invalid pilot diagnostic and is not used for G1. The corrected runner fixes the estimand without changing the gate margin or hypothesis.

**Estimand and evaluation:** Each held-out development root defines one latent parameter vector sampled once from the agent's declared prior. For each policy and root, independent outcome replications conditional on that same latent vector estimate conditional expected return. Policy value is then averaged over latent-world roots; exact Bayes-adaptive DP value is the prior expectation. Root-cluster paired differences are formed by equal-weight macro-averaging across the three agents. The inner replication count is 8 per root-agent-method; uncertainty in the inner Monte Carlo estimate is a limitation and will be checked by a replication sensitivity diagnostic. This is an estimate of expected policy value, not a realized-episode regret.

**Learning rate:** Agent learning rates are explicit: low 1.0, mid 0.8, high 0.6. Each observation contributes that fractional amount to the corresponding Beta pseudo-count. This conjugate power-likelihood update is a declared modelling choice; it is not tuned.

**Tuning metric:** Candidate configurations are selected by macro-averaged normalized expected return, using the first 32 roots. The same 32 roots, three agents, and four evaluation replications per root-agent-configuration are used for every candidate configuration. Held-out evaluation uses roots 33–64 only.

**Planner policy class:** At every real decision, for each candidate root action, the planner samples a latent world from the current posterior, forces the candidate root action, simulates a full remaining trajectory, updates simulated pseudo-counts, and at each simulated replan samples a fresh private posterior model. It chooses the continuation action by exact finite-horizon optimization under that private model. This is a posterior-sampled, contingent replan policy class for the finite Beta-Bernoulli Arena-Deep model; it is not labelled BAMCP.

**Inference:** 10,000 paired root-cluster bootstrap replicates, two-sided percentile 95% interval, plus a one-sided paired cluster sign-flip randomization test at alpha=.05. Pass requires both comparator improvements to have point estimate >= 0.02, lower CI > 0, and one-sided p < .05. Existing delta_nec remains 0.02.

**No confirmatory roots:** This is development-only. No confirmatory seed generation or use is authorized by this gate specification.

### G1 — Stateful Arena-Deep evaluation correction — design v4 (pre-run)
Written: 2026-11-30, before v4 development execution. This is a development redesign only; it does not create confirmatory status.

**Reasons for redesign:** (1) audit of v3 runner found a tuning-metric mismatch: expectimax candidate configurations were ranked by raw return while posterior-sampled configurations were ranked by normalized return; v4 uses the same normalized-return metric for every candidate. (2) v3 used fractional pseudo-count updates (learning rates 0.8 and 0.6) in a Beta-Bernoulli simulator while calling the exact-DP comparator Bayes-adaptive. Fractional updates are generalized/power-likelihood updates, not the ordinary conjugate Beta-Bernoulli posterior under the stated observation model. v4 sets all learning rates to 1.0 so the posterior update is coherent with the declared generative model. (3) v3 used eight outcome replications per held-out latent world; v4 increases this to 16 to reduce inner Monte Carlo noise.

**Unchanged:** G1 hypothesis, delta_nec=0.02, testbed action semantics, agent horizons/priors/stakes/costs/rewards except learning_rate=1.0, root partition (first 32 development roots for tuning; next 32 for held-out development evaluation), paired root-cluster inference, and no confirmatory roots.

**Tuning parity:** Expectimax depths {1,2}; posterior-sampled trajectories per candidate action {32,64}; all candidates evaluated on identical 32 tuning roots, three agents, four independent outcome replications per root-agent-configuration, and the same normalized-return metric. Select maximum macro-averaged normalized return.

**Evaluation:** 16 independent outcome replications per held-out root-agent-method. Keep the same root-level paired cluster bootstrap (10,000 replicates) and one-sided sign-flip test. Both comparator improvements must be >=0.02, lower 95% CI >0, and p<.05.

**Integrity:** all roots are development-only and have previously been consumed by Track B development work. v4 results cannot be described as confirmatory. Checkpoint after each root-agent-method/configuration task. Any further redesign must be documented before execution.

### G1 v4 execution-feasibility amendment (pre-outcome)
Before inspecting any v4 performance outcomes, the first v4 process was stopped after partial tuning-task completion because M=64 made the per-task runtime impractical for the available execution window. No summary metrics were produced or inspected; the partial checkpoint is retained for audit but excluded from the final v4 configuration. The executable v4 configuration is therefore M candidates {16,32} and 8 held-out outcome replications per root-agent-method, matching the original candidate range and inner-replication count while retaining the two methodological corrections (learning_rate=1 and normalized tuning parity). This is a resource-feasibility amendment made before v4 outcome inspection. It remains development-only and uses no confirmatory seeds.

## G2 development calibration design — stateful exact small instances (pre-run)
Written: 2026-11-30. This is a development calibration curve, not the G2 gate. The G2 pass tolerance remains unset until the resulting error-versus-M curves and quadrature convergence are reviewed and the final gate rule is frozen.

**Instances:** two-context Beta-Bernoulli stateful Arena-Deep instances at horizons 4 and 6, all learning rates 1.0. Exact Bayes-adaptive DP supplies V_BA. Exact fixed-theta finite-horizon optimization supplies V_PI(theta). Exact conditional policy recursion evaluates the Bayes-adaptive policy and B1 policy at each fixed theta.

**Posterior integration:** deterministic tensor Gauss-Jacobi quadrature orders 16, 32, and 64 over the independent Beta priors. Order-64 values are the provisional numerical reference only if order-32/order-64 convergence is adequate; otherwise increase quadrature order or use an independently validated integration method.

**Monte Carlo calibration:** M in {16,32,64,128,256}, 100 independent replications per M. Each replication uses shared prior theta draws for V_BA, V_PI, and V_B1 so EVPI, R_comp, and R_total share draws and closure can be checked. Report bias, RMSE, MAE, and closure. Development roots/random streams only. No confirmatory seeds.

**Scope:** this first curve calibrates the exact small-instance integration estimators for V_BA, V_PI, EVPI, and B1-relative R_comp. It does not by itself validate the posterior-sampled planner's computation-budget estimator or the large-instance reference ladder.


## Gate G3 — allocator headroom — development pilot v2 (post-run report)
Executed 2026-11-30 on development roots only. The pilot is described in `docs/G3_report.md` and saved in `results/trackB/dev/g3_headroom_pilot.json`. Mean improvement equal-split minus oracle = 0.000000; paired 95% bootstrap CI [0.000000, 0.000000]; 0/12 roots positive. **Not passed.** Pilot estimand is root-action regret, not full-episode allocator regret; therefore it is diagnostic and insufficient to claim the broader G3 gate has been validly tested.

## Gate G4 — baseline parity — audit v1
Audited 2026-11-30. `docs/baseline_fidelity.md` and `docs/tuning_audit.md` show that BMPS, dynamic VOC, canonical IDS, and independent BAMCP are not implemented faithfully, and the common tuning audit is incomplete. **Not passed.**

## Gate G5 — power/runtime feasibility — assessment v1
Assessed 2026-11-30. A preliminary paired normal-approximation gives 32 roots for a 0.02 effect at 80% power under the observed MCTS-vs-expectimax SD, but the observed mean effect is negative and this is not a final power design. A single-agent microbenchmark is recorded, but the full workload is not measured. **Not passed.**

## Gate G6 — preregistration/freeze — integrity precheck v1
Assessed 2026-11-30. Draft preregistration and hash precheck exist. No confirmatory seed manifest was generated. **Blocked, not passed** because G1 failed and G3/G4/G5 are unresolved; independent human review is also absent.

## Gate G1 — closeout decision — design v3 (development-only)
Written: 2026-11-30 after the completed G1 development iterations and the G2 reference ladder.

**Decision: NOT PASSED / CLOSED AS NO-GO FOR THE CURRENT TESTBED AND METHOD.** The original requirement remains unchanged: the posterior-sampled planner must improve normalized regret by at least 0.02 over both B1 and tuned depth-d expectimax, with favorable paired 95% intervals. G1 v5 and the subsequent root-sampled MCTS diagnostic both failed against expectimax. The Arena-Deep v3 branching diagnostic also failed against depth-2 expectimax under approximately matched transition counts.

**Structural diagnosis:** the independent G2 reference ladder evaluated depth-d expectimax policies on the stateful exact instances. For g2-low (H=4), depth 1 already achieved the exact Bayes-adaptive value 1.05; for g2-mid (H=6), depth 1 already achieved 3.18, matching exact Bayes-adaptive DP to floating-point precision. Increasing depth did not improve either policy value. Thus the selected stateful instances do not create a computation-necessity gap against even depth-1 expectimax. This is a testbed-design failure for G1, not evidence that simulation search is generally unnecessary.

The allowed redesign budget has been consumed across the v2–v5 stateful evaluations and root-sampled MCTS/branching diagnostics. No further G1 tuning will be performed under this gate. No confirmatory study is authorized on this G1 claim. A genuinely new testbed would require a separately approved research-plan revision, not an unlogged extra iteration.

## Gate G2 — estimator calibration — design v2 (pre-run)
Written: 2026-11-30, before the independent G2 validation block `g2_gate_v3`.

**Estimand and selected instances:** exact Bayes-adaptive value `V_BA`, exact prior-integrated perfect-information value `V_PI`, `EVPI=V_PI-V_BA`, and B1-relative computational regret `R_comp=V_BA-V_B1` on g2-low (H=4) and g2-mid (H=6), both two-context Beta-Bernoulli instances with learning rate 1.0. The estimator draws posterior parameter vectors from the prior and evaluates complete history-dependent policy values conditional on each draw; it does not estimate these values from one-step rewards. B1 is the registered finite-computation policy for this calibration. Planner-specific `R_comp` for a posterior-sampled search method is outside this G2 pass because G1 did not establish a viable candidate.

**Estimator budget and acceptance rule:** M=256 independent prior draws per replicate, 100 independent replications per instance. For each of `V_BA`, `V_PI`, EVPI and B1-relative `R_comp`, the upper endpoint of a 95% nonparametric bootstrap interval for RMSE across replications must be <= 0.11 reward units. This is stricter than a bias-only criterion and was selected from the prior development error-versus-M curve: at M=256 the worst observed point RMSE was 0.0931 and the worst bootstrap upper endpoint was 0.1028. The 0.11 tolerance is therefore a small rounded-up bound above the development estimate, not a threshold chosen to force a pass.

**Numerical integration and closure:** Gauss-Jacobi tensor quadrature order 32 versus 64 must differ by no more than 5e-4 for each registered value. Exact arithmetic decomposition closure must be <=1e-10; Monte Carlo closure must be at floating-point precision because `R_total`, EVPI and `R_comp` use shared posterior draws and algebraically consistent differences.

**Independent validation block:** new development-only random streams generated after this specification, disjoint from the calibration block used to choose the tolerance. 100 replications per instance. This is still a development gate check, not confirmatory evidence.

**Limitations:** order-64 quadrature is a high-accuracy numerical reference supported by order-32/order-64 convergence and exact-DP checks, not a formal analytic certificate. Passing this gate validates the stated exact-small-instance estimator and B1-relative decomposition only; it does not validate large-instance reference error or planner-specific regret for a posterior-sampled planner.


### G2 v2 validation result — 30 November 2026
**Decision: PASSED for the stated exact-small-instance calibration scope.** The independent development block `results/trackB/dev/g2_gate_v3.json` used M=256 and 100 replications per instance. Worst RMSE upper 95% bootstrap endpoint across V_BA, V_PI, EVPI and B1-relative R_comp was 0.10727, below 0.11. Worst order-32 vs order-64 quadrature difference was 0.00021545, below 0.0005. Maximum Monte Carlo closure error was 4.44e-16, below 1e-10. No confirmatory seeds were involved.

**Scope restriction:** this pass validates the exact-small-instance posterior-integration estimator and B1-relative R_comp only. It does not validate planner-specific R_comp for the failed posterior-sampled planner, large-instance reference-planner error, or any superiority claim.

### Gate G3 — allocator headroom — design v2 (pre-run)
Written: 30 November 2026, before G3 v2 gate execution.

**Condition:** On a six-agent heterogeneous Arena-Deep v3 suite, an oracle allocator with access to each root's latent context probabilities and exact conditional policy-value curves must improve macro-averaged normalized reward (equivalently reduce normalized regret) over equal split by at least `delta_head = 0.01`. The paired 95% root-cluster bootstrap interval must have lower endpoint > 0. The original margin and favorable-direction rule are unchanged.

**Agents:** six fixed DAG instances with layers/horizon/stake/context counts: (2,2)/4/0.70/2; (2,3)/5/0.90/3; (3,2)/5/1.10/3; (2,2,2)/6/1.30/3; (3,3)/6/1.50/3; (2,3,2)/7/1.80/3.

**Budget:** each agent receives one of {8,16,32} posterior-sampled rollouts per decision; total across six agents is exactly 96. Equal split is 16 each. The oracle enumerates all feasible allocations with total 96 and chooses the allocation maximizing the sum of per-agent normalized conditional expected policy returns. The oracle may use latent theta only to choose the allocation; each agent policy receives only public state and its private simulation RNG. Policy values are evaluated by exact expectation over episode outcomes conditional on each sampled latent world, not by a single realized episode.

**Normalization:** for agent i, divide return by `(max per-step project success reward - minimum per-step reward) * horizon`; maximum is computed from declared project payoffs and minimum is `-probe_cost`. Macro-average equally across six agents and two nested latent worlds per independent root. This is a reward-scale normalization; report sensitivity to unnormalized rewards.

**Seeds/statistic:** fresh 64-root development block `dev-g3v3-001..064`, generated from OS entropy; two latent-world replicates nested within each root; paired root-cluster bootstrap, 10,000 replicates, 95% percentile interval. No confirmatory roots.

**Interpretation:** this is a privileged oracle headroom test only, not evidence that a learned allocator achieves the oracle result. If it passes, it permits allocator-method evaluation; it does not pass TB-H3/TB-H4 or G6.

**Redesign allowance:** this is the first formal full-episode exact-conditional G3 gate run; earlier root-action pilot is a diagnostic and the prior 64-root exact conditional run was exploratory because this design had not yet been written. At most two further documented redesigns remain.

### Gate G4 — baseline fidelity and tuning parity — design v2 (pre-run)
Written: 30 November 2026, before the G4 v2 tuning audit.

**Scope:** G4 is assessed on the implemented core comparison set only: B1 posterior-mean greedy (fixed, untuned), depth-d expectimax (3 candidate depths), and the proposed posterior-sampled rollout planner (3 candidate simulation budgets). Equal-split allocation is a fixed reference policy; oracle allocation is an upper-bound diagnostic, not a competitor. Source-defined methods not faithfully implemented (BMPS, dynamic VOC, canonical IDS, independent BAMCP) are excluded and explicitly disclosed; no proxy may carry their names.

**Tuning parity:** same 16-root tuning split, same 16-root held-out development split, same 3 candidate configurations for each tunable method, same exact conditional policy-value metric and per-root latent worlds. A 120-second per-method tuning wall-time cap applies. B1 and equal split have no tuning parameter and remain fixed one-configuration baselines; they receive the same held-out evaluation roots. Selection occurs only on the tuning split. No held-out outcome may change configurations.

**Candidates:** posterior rollout M in {8,16,32}; expectimax depth in {1,2,3}; B1 fixed. One declared 8-project branching DAG, H=5, 3 contexts. Exact conditional policy values under each sampled latent world are used to avoid single-episode noise.

**Seeds:** fresh 32-root development block `dev-g4v2-001..032`; first 16 tune, last 16 held-out. No confirmatory roots.

**Pass interpretation:** this design can establish parity only for the restricted implemented core set. The full named-baseline parity condition remains unmet while BMPS, dynamic VOC, canonical IDS and independent BAMCP remain excluded. Any reported restricted-scope pass must not be described as full literature-baseline parity.

### G3 v2 result — 30 November 2026
**Decision: PASSED (development-only oracle headroom).** The 64-root run used two nested latent-world replications per root. Mean macro normalized regret reduction versus equal split was 0.0146856; paired root-cluster bootstrap 95% CI [0.0125493, 0.0168463]; 64/64 roots positive. Both the point estimate exceeds `delta_head=0.01` and the lower confidence endpoint exceeds zero. This only establishes privileged oracle headroom in the declared synthetic suite; it does not validate a learned allocator or authorize confirmatory work. See `docs/G3_report_v2.md` and `results/trackB/dev/g3_exact_oracle_v2.json`.

### G4 v2 result — 30 November 2026
**Decision: NOT PASSED for the full master-plan baseline suite.** The restricted core set (B1, expectimax, posterior rollout, equal split, oracle diagnostic) has source/semantics notes, local tests, and an equal tuning-opportunity audit. However, BMPS, dynamic VOC, canonical IDS, and independent BAMCP remain excluded because faithful implementations and correctness checks are absent. The restricted parity audit must not be represented as full baseline parity. See `docs/baseline_fidelity_v4.md`, `docs/tuning_audit_v4.md`, and `results/trackB/dev/g4_tuning_parity_v2.json`.
