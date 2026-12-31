# AETHER — Integrated Research Programme and Paper Plan

**Version:** 1.0, 1 December 2026  
**Status:** active research plan; development only; no v6 confirmatory run  
**Scope:** P0–P11 historical programme, Track A v3, Track B v4/v5, and the separate v6 repair cycle.

## 1. Project structure and evidence boundaries

AETHER is the project and proposed architecture name. The earlier framework label TRIAGE has a direct naming collision recorded in P11; do not use TRIAGE as the paper's distinctive algorithm name or imply ownership of that name. Use AETHER as the project/architecture label, subject to a final name search before submission.

The research history has four evidence layers:

1. **P0–P11:** original implementation, development studies, preregistration, confirmatory experiments, cross-phase analysis, and literature audit. This is historical evidence and remains immutable.
2. **Track A v3:** scientific audit and revised manuscript for the original study. It preserves P9's registered negative findings and labels post-hoc analyses as exploratory. It is not a new algorithm or an independent baseline.
3. **Track B v4/v5:** separately versioned follow-on benchmark designs and development/validation studies. Each version has its own testbed, protocol, seed family, and scope. Their results must never be pooled as though they came from one unchanged experiment.
4. **Track B v6:** a separate development cycle for the sequential mathematical formulation, canonical task-specific baselines, component-aware meta-policy, integrated allocator, and corrected runtime evaluation. It is not confirmatory and does not overwrite earlier versions.

P0–P11 and Track A are not competing algorithms. They are the historical system and its audit. Track B is a follow-on experimental programme. The final paper should compare AETHER's methods with external baselines in role-appropriate tasks, then explain what the historical and follow-on tracks collectively establish.

## 2. What the historical evidence actually establishes

### 2.1 P0–P11 and Track A

The integrated dossier reports:
- P1 T1 exact Bayes-adaptive DP agrees with top-down/bottom-up solvers on tested horizons H=4, 6 and 8.
- P2's original H1 estimator evidence was incomplete; the later registered P9 E1 tolerance failed.
- P4's functional/hard-budget engineering gate passed, but the P9 E2 non-inferiority/simulation-saving gate failed.
- P5's engineering gate passed, but P9 E3 did not show the registered global-allocation advantage; equal split had lower regret at N=16, 64 and 256, and equal-wall-clock throughput/fairness concerns remained.
- P6's PROBE development gate was met, but no regret advantage over exact DP or equal-compute superiority was established; Arena-N reward intervals included zero.
- P7 found a bounded exponential-forgetting benefit at lambda=0.90 in four tested synthetic shift regimes; BOCPD did not cross its registered alarm threshold.
- P8/P9 froze and executed the original confirmatory protocol. All five original primary hypotheses H1–H5 failed their registered gates.
- P10/P11 preserved the negative outcomes and identified substantial adjacent work plus the direct TRIAGE name collision.

Track A's paper must keep these outcomes visible. The forgetting result is bounded to the tested synthetic regimes. It is not evidence that the full AETHER architecture beats published methods.

### 2.2 Track B v4/v5

Track B versions are not interchangeable:

- The v1–v3 Arena-Deep path had a G1 no-go against tuned expectimax. This remains valid negative evidence about those testbed/method versions.
- Track B v4 redesigned the environment around complementary diagnostic information. Its G1–G5 passes and G6 freeze were development/freeze gates for that synthetic design. The 395-root confirmatory manifest remained unused; no confirmatory outcomes were collected.
- Track B v5.3.1 independently validated a narrow one-shot four-project allocation benchmark. Its dynamic allocator improved over equal split and fixed-prior allocation; its comparison with random feasible allocation was inconclusive. Depth-3 and dynamic allocation selected the same completed-project set. The oracle was diagnostic only.
- v5.3.1's H4 used an in-process SIGALRM software deadline. This is not equivalent to v6's parent-supervised process termination. Neither is hard real-time certification.
- The v5.3.1 audit explicitly states that BMPS, Dynamic VOC, canonical IDS, and BAMCP were not compared in that one-shot task.

These are useful, bounded results. They do not close the full literature comparison.

## 3. Central AETHER hypothesis

The decomposition identity alone is algebraic and is not claimed as a new theorem.

The falsifiable research question is:

> Under matched information access, computation budgets, and end-to-end wall-clock constraints, does explicitly estimating information-related and computation-policy regret components help a meta-controller choose among obtaining information, spending computation, and acting—and does this improve decision quality or resource efficiency relative to the strongest applicable established methods?

The intended architecture has three decision types:

- **COMPUTE / THINK:** perform an internal computation when its expected marginal reduction in the computation-policy gap justifies its cost.
- **PROBE / OBSERVE:** obtain an external observation when its expected decision value justifies the opportunity cost. In v6.1 Arena, PROBE is a paid three-trial Beta-Binomial diagnostic batch; HARVEST remains one reward-bearing Bernoulli observation.
- **ACT / STOP:** commit when neither additional computation nor information acquisition is worthwhile.

A separate allocator distributes a shared computation budget across projects/agents using absolute marginal value, not CRR alone.

## 4. Mathematical discipline required before paper claims

### 4.1 The identity

For one fixed Bayesian sequential problem, define a Bayes-adaptive optimal policy value \(V_{BA}\), a perfect-information value \(V_{PI}\) that grants knowledge of the persistent latent parameter but no extra actions/sensors/time, and the independently evaluated value of a randomized admissible approximate policy \(\hat\pi_c\). Then:

\[
EVPI = V_{PI}-V_{BA},
\qquad
R_{comp}=V_{BA}-\mathbb E[V^{\hat\pi_c}],
\qquad
R_{total}=V_{PI}-\mathbb E[V^{\hat\pi_c}],
\]

so \(R_{total}=EVPI+R_{comp}\) by adding and subtracting \(V_{BA}\).

The proof requires:
- identical horizon, rewards, physical actions, observation opportunities and constraints;
- the perfect-information oracle receives only the latent parameter, not extra resources;
- the approximate policy is admissible under the Bayes-adaptive policy class;
- internal planner randomness is independent of the true latent parameter conditional on the public history;
- for the static Beta-Bernoulli Arena, `learning_rate=1`; discounted pseudo-count updates are a non-Bayesian forgetting filter and must be evaluated as a separate nonstationary/approximate-filter variant, not as exact static-parameter Bayes.
- evaluation occurs in independently sampled true worlds, not in the planner's sampled model;
- replanning randomness is averaged over the complete policy execution.

### 4.2 Terminology correction: R_comp is not automatically reducible

The v6 definition correctly notes that \(R_{comp}\) includes finite computation, approximation error, structural bias, search randomness and early stopping. Therefore it is a **computation-policy gap relative to the Bayes-adaptive optimum**, not automatically a quantity that more simulations will monotonically remove.

Do not claim that \(R_{comp}\) necessarily decreases with budget. That is an empirical property of a specified algorithm family and benchmark. A structurally biased planner may plateau or become worse with more computation.

Recommended paper language: "computation-policy regret" or "computational gap" when discussing the broad estimand. Reserve "compute-reducible" for a separately measured marginal reduction under a validated computation action.

### 4.3 CRR is secondary

\[
CRR=\frac{R_{comp}}{R_{comp}+EVPI}
\]

is undefined when the denominator is zero, and it is not a direct allocation objective. It can hide scale: two decisions can have the same ratio but radically different absolute stakes. v6 should use absolute marginal component reductions per measured cost for routing/allocation. Report CRR only as a descriptive secondary diagnostic with confidence intervals and explicit zero-denominator handling.

### 4.4 PROBE value must be tied to EVSI

For a single decision with the same action-value functions and observation model, expected reduction in posterior EVPI equals expected value of sample information (EVSI). In the sequential setting, however, a scalar \(H_{eff}\) multiplier is only an approximation to future reuse. It must be tested against exact Bayes-adaptive DP on small instances and against canonical information policies where their action semantics match. The myopic rule is not a substitute for full Bayes-adaptive planning.

### 4.5 Estimation uncertainty

Meta-actions are chosen using estimated marginal reductions. AETHER must not route on noisy point estimates alone without reporting uncertainty. Add a preregistered uncertainty-aware analysis (for example, lower confidence bound on marginal reduction per cost, or a calibrated posterior expected utility) and compare it with the point-estimate router. Tune this only on development roots.

## 5. Related work and overlap boundaries

The core prior art is not optional background; it determines the exact claims we can make.

- **Metalevel computation selection:** Hay et al. (2012) provide a Bayesian metalevel theory for selecting simulations/computations; Callaway et al. (2018) learn metalevel computation-selection policies using VOI/VPI features and Bayesian policy search. AETHER cannot claim generic learned computation selection as new.
- **Static/Dynamic VOC:** Sezener & Dayan explicitly value MCTS computations and account for future computations/actions. AETHER must compare against this on the same computation-tree semantics.
- **IDS/V-IDS:** Russo & Van Roy formalize information-directed object-level exploration. Diaz & Ghate (2025) extend information-directed policy sampling to episodic Bayesian MDPs. AETHER must not claim generic regret/information balancing or label a metalevel adaptation as canonical IDS.
- **BAMCP:** Guez, Silver & Dayan use root-sampled Bayesian models in MCTS for Bayes-adaptive planning. AETHER's posterior-sampled planner must be compared faithfully.
- **General planning metareasoning:** Lin et al. (2015) formalize metareasoning for MDP planning, use BRTDP-derived bounds for approximate VOC, and define a metareasoning-gap measure. This is close to AETHER's computation-policy gap and must be compared directly.
- **Learned planner stopping:** Budd et al. (2024) learn performance profiles to decide whether to continue planning or execute and tune planner parameters. This overlaps THINK/stopping.
- **Real-time planning budgets:** Muppidi et al. (2026) learn state-dependent planning budgets in real-time RL; Magnino et al. (2026) learn adaptive solver budgets for real-time robot control. These are close to THINK/runtime and must be discussed.
- **Anytime certification:** Massas & Indelman (2026) derive deterministic anytime bounds and root-action certification for robust MCTS; Barenboim & Indelman (2026) provide anytime deterministic guarantees for online POMDP planning. These are relevant stopping/certification comparators where assumptions match.
- **Dynamic simulation allocation:** Kowalski et al. (2026) allocate simulation effort across determinization trees. This is directly relevant to shared simulation allocation.
- **Active sensing:** Veiga & Renoux (2023) survey decision-theoretic information gathering; AETHER's PROBE must be distinguished from existing active-sensing and Bayesian information-acquisition formulations.
- **Shared-budget benchmarks:** R³-Bench (Wang et al., 2026) and FutureWeaver (Jung et al., 2025) show that shared-budget allocation is already active in multi-problem and multi-agent reasoning settings. Domain/resource differences must be stated, not used to imply no overlap.

The plausible distinction is narrower: a *single operational controller* that estimates information-related and computation-policy gaps separately, chooses between external information and internal computation, and allocates a common resource budget across Bayesian sequential decision problems. That is a hypothesis to test, not a novelty claim. The related-work section must include exact algorithmic differences and a final up-to-date search immediately before submission.

## 6. Benchmark portfolio: no false universal leaderboard

The named methods solve different computational problems. A single pooled leaderboard is invalid. Use separate panels and a final integrated panel only where all methods face the same legal meta-action set.

| Panel | Problem | Canonical comparators | AETHER component |
|---|---|---|---|
| A — sequential Bayesian control | Persistent unknown transition/reward parameters; multi-step actions and observations | Exact Bayes-adaptive DP on small cases, B1, depth-d expectimax, canonical BAMCP, PSRL where applicable | Full AETHER meta-policy and Bayes-adaptive planner |
| B — computation selection | Known dynamics, uncertain computation outcomes, explicit computation actions | BMPS, Static VOC, Dynamic VOC, UCT, exact metalevel DP on small cases | THINK / stopping |
| C — information acquisition | Partial-feedback Bayesian bandit/control with action-dependent observations | Canonical IDS, V-IDS, KG, Thompson sampling, greedy/UCB where applicable | PROBE / information-side policy |
| D — shared-budget allocation | Heterogeneous projects sharing a fixed compute budget and deadlines | Equal split, fixed prior/stake, random feasible, local adaptive, applicable BMPS/VOC variants, oracle upper bound (diagnostic only) | Marginal-R_comp allocator |
| E — integrated meta-decision | Same environment exposes COMPUTE, PROBE and ACT choices, plus shared resource constraints | Best deployable composition of validated canonical components, ablations, equal-share and fixed-policy controllers | Full AETHER |

### 5.1 Canonical baseline rules

- **BMPS:** reproduce the metalevel policy-search formulation and constrained VOI1/VPI/VPI-sub/cost features. Compare with exact metalevel DP on small tasks.
- **Static/Dynamic VOC:** Sezener & Dayan explicitly define computation values for MCTS, including non-myopic future-computation effects. Use the published computation-tree assumptions and value recursions; validate exact toy trees before larger Monte Carlo runs.
- **IDS/V-IDS:** keep canonical IDS on object-level partial-feedback tasks. Do not relabel an IDS-inspired computation selector as canonical IDS.
- **KG:** compare as one-step information acquisition on tasks where its action semantics match.
- **BAMCP:** Guez, Silver & Dayan's Bayes-Adaptive Monte-Carlo Planning samples one model from the current posterior at the root of each simulation, holds it fixed along that trajectory, and updates the traversed belief-history tree. v6.1 repaired child-node registration; pre-repair pilots did not build a persistent deeper tree and are invalid for BAMCP fidelity claims. Do not relabel PSRL or posterior-sampled full-episode rollouts as BAMCP.
- **Exact DP/oracles:** calibration/upper-bound references only on their declared problem semantics. Oracle access is never counted as deployable performance.

Every implementation needs a paper/version citation, deviation register, unit/property tests, a canonical toy example, and an independent source-level fidelity audit.

## 7. Integrated experiment design

The integrated panel must make the AETHER question testable without forcing unrelated baselines into one task.

### 6.1 Shared environment contract

A separate delayed-commitment Arena prototype now models prepare → invest → harvest with a three-trial diagnostic PROBE. It is a development testbed candidate, not yet an accepted benchmark: exact DP already memoizes about 1.0 million states at H=8, K=3, and its baseline policy comparison has not been validated. Pre-batch chain pilots are superseded.

- Persistent latent parameters are sampled once per episode.
- Public observations update the posterior; internal planner samples never reveal the true parameter.
- The environment includes delayed reward and action-dependent information opportunities.
- COMPUTE actions consume a declared internal budget and may reduce computation-policy regret.
- PROBE actions have an explicit opportunity cost and return observations under a declared observation model.
- ACT commits to a legal domain action.
- Multiple projects/agents may share a common budget with minimum-share and deadline constraints.
- Every method receives the same initial posterior, public history, legal actions, true-world root, observation access, and resource constraints.

### 6.2 Required methods and ablations

1. Full AETHER: component-aware COMPUTE/PROBE/ACT router plus shared allocator.
2. Compute-only AETHER.
3. Information-only AETHER.
4. Component-blind/combined-scalar ablation.
5. Fixed-budget and equal-split controllers.
6. Best validated canonical composition with the same legal meta-actions.
7. Meta-greedy reference.
8. Exact Bayes-adaptive DP on small instances.
9. Privileged oracle upper bound, clearly marked non-deployable.

A method may be marked N/A where its published formulation does not apply. Any adaptation must be separately named and described.

### 6.3 Matched resources

Report two separate comparisons:
- equal primitive computation/simulation/query budget;
- equal end-to-end wall-clock budget.

Wall-clock includes posterior inference, planner, meta-controller, allocator, environment transitions, scoring, IPC, and logging. Report p50/p95/p99/max, timeout rate, fallback quality, throughput, memory, and fairness. Pin hardware and record OS/runtime/load controls.

### 6.4 Statistical plan

- paired root-cluster design;
- development-only tuning with equal configuration/search budget;
- fresh disjoint confirmatory roots only after G0–G5 pass;
- preregistered primary endpoints and practical margins;
- cluster bootstrap confidence intervals and multiplicity correction;
- report effect sizes and all negative/inconclusive results;
- no threshold, margin, or exclusion changes after confirmatory outcomes are inspected.

## 8. Current v6 gate status

| Gate | Current status |
|---|---|
| G0 — theorem and estimand review | Mathematical specification drafted; independent human expert review outstanding |
| G1 — genuine computation necessity | Not passed: BAMCP has not reliably beaten depth-2 expectimax in existing development pilots |
| G2 — estimator calibration | Partial toy checks only; full exact-DP calibration ladder and reference-error audit incomplete |
| G3 — deployable allocation headroom | Not run for v6 deployable allocator |
| G4 — canonical baseline fidelity/tuning parity | Partial implementations; source-level fidelity and equal tuning audit incomplete |
| G5 — power and end-to-end runtime | Not run for full integrated workload; cold process startup currently exposes a deadline feasibility issue |
| G6 — preregistration/freeze | Blocked; no v6 confirmatory manifest exists |

A failed gate is a scientific result. Do not change margins or redesign on confirmatory roots.

## 9. Paper architecture

1. Abstract: only results supported by completed experiments.
2. Introduction: distinguish information limits from computation-policy gaps as a testable metareasoning question.
3. Related work: metareasoning/BMPS, VOC, IDS/V-IDS, KG, BAMCP, Bayesian planning, real-time computation and shared-budget allocation.
4. Formal problem and estimands: policy classes, EVPI, computational gap, reference error and assumptions.
5. Historical Track A: preregistered design, confirmatory results, failures, bounded forgetting result, post-hoc analyses clearly separated.
6. Track B methods: versioned benchmark portfolio, canonical methods, AETHER integrated architecture, preregistration and resource matching.
7. Track B results: populate only from validated saved outputs; distinguish v4, v5.3.1 and v6.
8. Cross-track synthesis: what the follow-on resolves and what it does not; never retroactively turn Track A failures into passes.
9. Limitations: synthetic benchmarks, benchmark construction, external validity, estimator error, excluded methods, runtime/hardware, human review and author declarations.
10. Conclusion: bounded claims only.

## 10. Immediate work sequence

1. Complete source-level audit of all v6 algorithms and canonical toy tests.
2. Repair/validate VOC, BMPS, IDS/V-IDS, KG and BAMCP independently.
3. Finish exact Bayes-adaptive DP calibration and estimator error bounds.
4. Redesign G1 only on development roots; if BAMCP cannot beat depth-d expectimax in a fair, meaningful task, report that and narrow the claim.
5. Implement uncertainty-aware COMPUTE/PROBE decisions and test the PROBE/EVSI link.
6. Integrate the router and allocator into the sequential benchmark.
7. Establish oracle allocation headroom and a deployable dynamic allocator.
8. Solve H4's process-start/deadline architecture and run full-path workload tests.
9. Complete equal tuning/resource comparisons and power analysis.
10. Obtain independent human mathematical/method review.
11. Freeze v6 preregistration and disjoint seeds only after G0–G5 pass.
12. Write the integrated paper with every statement traceable to a version, source, configuration, seed family, run ID and analysis script.

## 11. Archive access and immutability note

The current working container contains the uploaded v6 development ZIP and the audit-chat export. The complete P0–P11/Track A/Track B dossier is available as indexed Library text, but the historical source ZIPs described by that dossier are not currently available as raw source archives in this working container. Accordingly, this v6 repair copy is separate; no historical source archive has been edited. A true repository-level merge into the original main project requires the corresponding original source archive to be present.
