# AETHER — Complete Research Project Dossier and Integrated Paper Sourcebook

**Coverage:** P0–P11 foundation + Track A v3 + Track B full-scope follow-on  
**Prepared:** 30 November 2026  
**Purpose:** One detailed source document for writing the eventual AETHER research paper, technical report, author handoff, and reviewer package.

> **Scientific-status warning:** This dossier combines the completed P0–P11 record, Track A v3, and the intended Track B study. Track B is included comprehensively as the planned follow-on, but it is **not represented as completed**. Its results, gate outcomes, confirmatory statistics, and conclusions must be populated only from saved outputs after execution. No positive result has been invented. Track A's registered negative findings are preserved.

## How to use this file

1. Sections 1–8 provide the integrated project narrative and technical reference.
2. Section 9 provides the evidence ledger and publication boundaries.
3. Section 10 describes the integrated paper structure to use after Track B is complete.
4. Appendices reproduce the approved TRIAGE master plan and complete Track A v3 manuscript.
5. Before submission, update every number from source outputs, complete independent human review and author-owned declarations, and format for a selected venue.

**Source identity:** The full original master plan and Track A v3 draft are reproduced below from the read-only P0–P11 + Track A v3 archive. The source archive's recorded integrity check was 417/417 P0–P11 files and 33/33 Track A v3 files verified. This document does not supersede the original source files, preregistration, run index, seed ledger, or hashes.

---

# 1. Project identity and research motivation

## 1.1 Project and framework

- **Project:** AETHER.
- **Framework:** TRIAGE — Think, Probe, or Act.
- **Research domain:** Bayesian decision-making under opponent/model uncertainty, limited computation, and shared computational budgets.
- **Core problem:** agents must decide not only what action to take, but whether to think longer, gather information, or act now; multiple agents may also compete for a common simulation budget.

The research programme combines five ideas:

1. A diagnostic decomposition separating model/information uncertainty from computational decision error.
2. Estimators for the decomposition terms using posterior samples and rollout data.
3. A THINK router for deciding whether further simulation is worthwhile.
4. A PROBE rule for deciding whether an information-gathering action is worth its immediate cost.
5. A global allocator for distributing a shared computation budget across agents.

The work evolved through three linked but distinct research tracks:

- **P0–P11:** original TRIAGE framework implementation, testbeds, development studies, preregistration, confirmatory experiments, cross-phase analysis, and novelty audit.
- **Track A v3:** scientific audit and manuscript revision of the original work, preserving all confirmatory failures and narrowing claims.
- **Track B:** separately preregistered follow-on study intended to test the ideas in a genuinely multi-step, stateful Bayesian environment with delayed rewards and information-gathering actions.

## 1.2 Why this problem matters

A decision can be limited by two different things.

**Model uncertainty:** the agent does not know which opponent/environment model is true. More simulation under an unchanged posterior may refine value estimates but does not itself reveal the true model.

**Computational error:** the agent has not yet computed well enough to select the best action under its current posterior-predictive objective. More computation may reduce this error.

A generic uncertainty score can conflate these two limitations. If the remaining regret is primarily due to model uncertainty, additional computation may have little value. If it is primarily computational, stopping too early may sacrifice decision quality.

TRIAGE proposes three routes:

- **THINK:** allocate more computation when its expected marginal decision benefit exceeds its cost.
- **PROBE:** take an information-gathering action when the observation can improve future decisions enough to offset the immediate cost.
- **ACT:** execute the best current posterior-predictive action when neither further computation nor probing is worthwhile.

For multiple agents, the framework also asks how a common simulation budget should be allocated across agents with different states, uncertainty, deadlines, and stakes.

## 1.3 Overall research question

Can a decomposition of decision regret into information-related and computation-related components be estimated reliably and used to improve stopping, information gathering, and shared-budget allocation in Bayesian planning problems?

The question is deliberately empirical. The algebraic decomposition alone is elementary; the research burden is to define the estimands correctly, estimate them accurately, build useful decision rules, compare them fairly with strong baselines, and show where they do and do not help.

---

# 2. Formal framework

## 2.1 Decision model

Let:

- \(D\) be the observations available at a decision point.
- \(\theta\) be the latent opponent or environment parameter.
- \(P(\theta\mid D)\) be the agent's posterior.
- \(A\) be the root-action set.
- \(Q_a(\theta)\) be the expected return of root action \(a\) under parameter \(\theta\), with the continuation policy explicitly specified.
- \(\bar Q_a = \mathbb E_{\theta\mid D}[Q_a(\theta)]\) be the posterior-predictive action value.
- \(a_B = \arg\max_a \bar Q_a\) be the Bayes action under the posterior-predictive objective.
- \(a_c\) be the action selected by a finite computation procedure.

The exact definition of \(Q_a\), the continuation policy, the posterior update, and the randomness averaged over must be specified for each experiment. One-step identities must not silently be generalized to multi-step or posterior-sampled planners.

## 2.2 Expected value of perfect information

For the specified value functions,

\[
EVPI_\theta(D)
=
\mathbb E_{\theta\mid D}\left[\max_a Q_a(\theta)\right]
-
\max_a \mathbb E_{\theta\mid D}[Q_a(\theta)].
\]

EVPI is nonnegative under the usual finite-action setup. It measures the expected value of knowing the latent parameter before choosing an action, relative to choosing the best action under the current posterior.

Interpretation boundaries:

- EVPI depends on the posterior and the specified value functions.
- More Monte Carlo computation under an unchanged posterior does not itself create new environmental information.
- A real probe can change future information by producing an observation that updates the posterior.
- High EVPI does not, by itself, prove that a particular probe action is useful.

## 2.3 Computational regret

For an action selected by a computation policy,

\[
R_{\mathrm{comp}}(a_c;D)
=
\max_a \mathbb E_{\theta\mid D}[Q_a(\theta)]
-
\mathbb E_{\theta\mid D}[Q_{a_c}(\theta)],
\]

with the expectation over computation randomness stated explicitly whenever the selected action is randomized.

This term measures posterior-predictive loss caused by the computation policy failing to select the Bayes action. It is potentially reducible by better computation. It is not automatically identical to every empirical rollout regret; action distributions, estimands, continuation policies, and averaging conventions must align.

## 2.4 Decomposition

Under the specified value functions and required conditional-independence assumptions,

\[
\mathbb E_{\theta\mid D}[\max_a Q_a(\theta)]
-
\mathbb E_{\theta\mid D}[Q_{a_c}(\theta)]
=
EVPI_\theta(D)+R_{\mathrm{comp}}(a_c;D).
\]

The identity follows by adding and subtracting the posterior-predictive optimal value. It is not, by itself, a novel theorem. The research contribution sought is the estimation and operational use of the components under explicit assumptions.

**Critical Track A qualification:** the Track A v3 review states that the proposition is valid only with an explicit conditional-independence/averaging statement. If computation randomness \(\xi\) is conditionally independent of the latent parameter given observed data, the stated identity applies in that representation. If a planner samples a posterior parameter and uses that same sample to select its action, the selected action may depend on the sampled parameter conditional on observed data. The identity cannot simply be reused unchanged. A posterior-sampled Track B planner therefore needs a derived joint decomposition or a clearly restricted estimator definition.

## 2.5 Compute Reducibility Ratio

The original diagnostic is

\[
CRR=\frac{R_{\mathrm{comp}}}{R_{\mathrm{comp}}+EVPI_\theta},
\]

when the denominator is positive.

Intended interpretation:
- larger CRR: a larger share of the measured regret is computationally reducible;
- smaller CRR: a larger share is attributed to model uncertainty under the current posterior.

Limitations:
- CRR is scale-free; identical ratios can correspond to very different absolute regret magnitudes.
- It is degenerate at boundaries.
- It is undefined at mathematical \(0/0\).
- It cannot alone determine allocation because absolute value, cost, deadline, future reuse, estimator uncertainty, and policy quality also matter.

The implemented P0–P11 operational convention is:

\[
CRR_{\mathrm{op}}
=
\frac{R_{\mathrm{comp}}}
{R_{\mathrm{comp}}+\max(0,EVPI_{\mathrm{raw}})}.
\]

Raw EVPI is preserved for diagnostics. Only negative finite-sample EVPI is clipped for the operational CRR, with a diagnostic status. Negative computational regret is treated as an invalid estimator result. When both operational components are zero, the implementation emits an explicit `zero_total_regret` status and an engineering fallback. This is an operational edge-case convention, not a change to the underlying mathematical definition.

---

# 3. TRIAGE: THINK, PROBE, ACT

## 3.1 THINK — adaptive computation

THINK decides whether another simulation batch is worth its cost.

The original design uses a knowledge-gradient (KG)-style signal. It estimates how much another batch may improve the best posterior-predictive action value and compares expected marginal value per unit cost against a computation price or threshold.

Conceptual procedure:

1. Draw posterior opponent-model samples.
2. Initialize a rollout table indexed by root action and posterior sample.
3. Run a minimum batch of simulations.
4. Estimate posterior-predictive action values and Monte Carlo uncertainty.
5. Estimate EVPI and computational regret using the declared estimator.
6. Calculate the expected marginal value of another batch.
7. Continue while marginal value exceeds the declared price and budget/deadline constraints permit.
8. Otherwise route to PROBE or ACT.

Two modes were implemented:
- **Cost-penalized:** stop when expected value of further computation is below its price.
- **Budget-constrained:** maximize decision quality under a hard simulation budget.

Track A later found that posterior-mean action values are exactly computable in the one-step Arena-N path. This means the one-step rollout estimator can spend computation estimating a quantity that is available directly from posterior means.

## 3.2 PROBE — information gathering

PROBE asks whether an action with an immediate cost can produce an observation that improves later decisions enough to justify that cost.

The heuristic uses:
- an action-conditioned observation model,
- posterior reweighting after a hypothetical observation,
- expected EVPI reduction,
- an effective future reuse count \(H_{\mathrm{eff}}\),
- immediate opportunity cost relative to the best current action.

The schematic rule is

\[
\mathrm{PROBEValue}(p)=H_{\mathrm{eff}}\Delta EVPI(p)-\Delta_p.
\]

A probe is selected when its estimated value is positive and it is the best available probe. The original design requires that feedback depend on the agent's own action; if the same observation arrives regardless of the action, probing has no information value in the intended model.

The implementation records importance-sampling effective sample size (ESS). If ESS falls below the specified fraction of the particle count, fresh samples are drawn from the conjugate posterior update. PROBE is a myopic approximation, not a general solution to full Bayes-adaptive planning.

## 3.3 ACT — execute the current action

ACT chooses the best current posterior-predictive action after determining that further computation and probing are not worthwhile.

The router logs route reason and diagnostics such as action values, EVPI, computational regret, CRR, KG, simulations used, ESS, and latency.

## 3.4 Global shared-budget allocator

For \(N\) agents sharing a finite simulation budget, the original allocator uses a global priority structure (heap) to allocate the next computation batch to the agent with the largest current priority.

The allocator must account for:
- minimum initial shares,
- readiness and deadlines,
- cached-plan or greedy fallback when an agent is not served,
- budget exhaustion,
- per-agent and aggregate regret,
- fairness,
- throughput and end-to-end latency.

Track A's confirmatory implementation used a KG × CRR priority. Track B's new design instead proposes allocating by expected marginal reduction in \(R_{\mathrm{comp}}\) per unit cost, with a minimum-share floor and no CRR term in the index. The two formulations must not be conflated.

---

# 4. P0–P11: complete foundation and experimental history

## P0 — setup, definitions, integrity, research design

P0 established project structure, runtime/dependency controls, claim chart, novelty materials, and integrity checks. It set up the phased acceptance-gate process and required that the approved master plan remain unchanged while later status supplements record actual implementation.

The local artifact/integrity gate passed. External novelty verification, independent red-team review, and external research alerts remained open. The environment used an owner-approved CPython 3.13.5 override. The dependency lock is pinned for Linux x86_64 but is not a fully hash-locked cross-platform environment.

## P1 — T1 repeated Bayesian game and exact DP oracle

P1 implemented the small repeated-game testbed T1 and an exact Bayes-adaptive dynamic-programming solver.

T1 uses contextual Dirichlet opponent-response rows. Posterior state is represented through counts, and the exact solver memoizes the relevant belief/state/horizon structure. Top-down and bottom-up solvers agree on tested horizons H=4, 6, and 8. H=8 contains 24,310 reachable states in the recorded benchmark.

T1 is used for:
- exact small-instance calibration,
- estimator correctness,
- regret and information-gathering comparisons,
- approximate Bayes-adaptive planner validation.

The exact oracle applies only to the exact T1 transition, reward, observation, and posterior semantics. It is not automatically an oracle for a different environment.

## P2 — posterior model, rollout table, EVPI, computational regret, CRR

P2 implemented posterior modelling and rollout-table machinery. It included EVPI and computational-regret estimates, CRR diagnostics, and explicit edge-case handling.

The estimator path separates posterior model samples, root actions, simulated returns, sample means/variances, posterior-predictive values, and reducibility diagnostics.

Historical H1 evidence remained limited: the high-sample EVPI reference was numerical rather than analytic, and the full noisy multi-step split-sample estimator claim was not established. P8/P9 later operationalized a specific one-step tolerance for E1; the result failed that registered tolerance.

## P3 — Arena-N and opponent-policy library

P3 introduced Arena-N, an asynchronous boss-versus-player abstraction. Multiple independent duels share a per-tick simulation budget. Agents become ready at different times and may have hard decision deadlines. An unserved agent uses a cached plan or greedy fallback.

Boss actions: QuickAttack, HeavyAttack, AreaAttack, Dodge, Block, Reposition.

Player actions: LightAttack, HeavyAttack, Dodge, Block, Retreat.

The boss-perspective payoff range is 7 (maximum 4, minimum −3). The opponent library includes scripted, stochastic, reactive, non-Markov, and shifting policies. Held-out test-only policy families are separated from development.

A prediction-relevance test compares an oracle opponent model with a uniform model. Development work showed that the oracle can change selected actions in some policy/state cells. This is an exact synthetic-policy oracle diagnostic, not evidence of learned-predictor generalization to real opponents.

## P4 — THINK router

P4 implemented the decomposition-aware THINK router with cost-penalized and budget-constrained modes, KG references, hard-budget handling, and controlled ablations.

The functional/hard-budget engineering gate passed. This does not establish historical superiority over KG-only or entropy-threshold baselines. P9 E2 later tested non-inferiority and simulation savings and failed its registered non-inferiority gate.

## P5 — shared-budget global allocator

P5 implemented a shared-budget global heap allocator and compared it with equal split, entropy-proportional, round-robin, and per-agent adaptive allocation baselines.

It included sustained equal-budget N sweeps, allocator-time studies, fairness metrics, and precision reanalysis. The engineering gate passed, but development evidence only partially supported the original H3 idea.

P9 E3 failed: equal split had lower regret at N=16, 64, and 256; N=4 was inconclusive; no significant monotonic growth in the global-minus-equal advantage with N was established. Global allocation had lower fairness and worse equal-wall-clock throughput in the recorded confirmatory analysis.

The historical equal-wall-clock comparison measured allocator-call compute time, not full planning + environment stepping + logging latency. Track B explicitly plans a more complete end-to-end timing audit.

## P6 — PROBE and approximate BAMCP-style baseline

P6 implemented PROBE in T1 and Arena-N, ESS fallback, per-policy \(H_{\mathrm{eff}}\) calibration, multi-episode Arena-N evaluation, exact-DP calibration, and deadline/fairness stress tests.

The master-plan P6 development gate was recorded as met. However:
- no T1 regret advantage over exact DP was established;
- Arena-N reward intervals included zero;
- no equal-compute superiority claim was supported;
- B8 remained an approximate BAMCP-style implementation and was not independently reviewed;
- the PROBE API and evidence boundaries were documented.

B8 must not be described as an independent canonical BAMCP baseline.

## P7 — forgetting and shift adaptation

P7 tested no forgetting, exponential forgetting, row-wise BOCPD, and an oracle-known-shift reset diagnostic under four synthetic regimes: abrupt full-model, abrupt single-context, gradual full-model, and scheduled full-model shifts.

On development seeds, \(\lambda=0.90\) reduced cumulative normalized regret relative to no forgetting in all four tested regimes. BOCPD did not cross its alarm threshold in the recorded development events. This is bounded support for the tested synthetic regimes, not a universal optimal forgetting rate or successful BOCPD detection.

## P8 — preregistration freeze

P8 operationalized E1–E7, froze the test-seed manifest, config/source hashes, integrity record, and Git freeze tag.

The first candidate seed family was retired after smoke-test exposure. The final confirmatory family was freshly generated and untouched at freeze. P8 preserved the original master plan unchanged and documented the E3 amendment path.

## P9 — confirmatory E1–E7

P9 completed seven registered experiment outputs, bound them into `P9_RUN_INDEX.json`, and recorded seed use and amendments. All five registered primary hypotheses H1–H5 failed their predeclared gates.

### E1 / H1 — estimator validity

The numerical EVPI reference was 0.313669 with Monte Carlo SE 0.000206 raw payoff units. The frozen normalized EVPI RMSE tolerance was 0.01. It failed at every tested \(M\in\{4,8,16,32,64\}\); at M=64 the RMSE was 0.01783. EVPI remained flat across rollout budgets under paired posterior draws, but computational regret did not decrease monotonically at every M. The full noisy multi-step split-sample estimator claim remains untested.

### E2 / H2 — THINK non-inferiority

THINK mean normalized decision regret was 0.16892 versus 0.13654 for the 512-simulation reference. The paired difference was +0.03238 with 95% CI [0.01035, 0.05532]. The one-sided 95% upper bound was 0.05169, exceeding the registered non-inferiority margin \(\delta=0.02\). Non-inferiority failed.

THINK used 11.76 simulations per decision versus 48 for B4/B5/B6/B7. This is a compute-saving observation paired with failure to meet the registered quality criterion; it is not a successful quality-preserving savings claim.

### E3 / H3 — shared allocator

Global allocation had higher regret than equal split at N=16, 64, and 256; N=4 was inconclusive. The global-minus-equal gap did not show a significant growth pattern with N. Global fairness was lower, and equal-wall-clock throughput was substantially worse. The original E3 run and first amendment streams were retired according to the documented interruption/amendment protocol; amendment 2 used a fresh seed family and is the result-bearing E3 run.

### E4 / H4 — PROBE

PROBE did not establish an improvement over ACT/IDS and did not meet the \(\epsilon=0.02\) exact-DP criterion. Arena-N normalized reward intervals included zero. B8 exact-DP calibration improved at 2,048 simulations but remained approximate.

### E5 / H5 — CRR predictive index

The held-out Spearman correlation between pilot CRR and quality-qualified savings was -0.250, 95% CI [-0.439, -0.046]. The registered threshold was at least +0.60, so H5 failed.

### E6 — shift handling

Exponential forgetting with \(\lambda=0.90\) reduced cumulative normalized regret relative to no forgetting in all four synthetic shift regimes after Holm correction. BOCPD alarm detection was 0/40 per regime at the registered threshold. This is a bounded positive result for the tested synthetic regimes.

### E7 — posterior sample sensitivity

The M={4,8,16,32,64} sensitivity path showed no monotonic regret improvement. More posterior samples did not guarantee monotonic improvement in decision quality.

## P10 — cross-phase analysis

P10 generated Pareto curves, non-inferiority synthesis, phase diagrams, shift/recovery analysis, and a machine-readable claim ledger. It did not change registered P9 hypotheses or reinterpret failed gates as passed.

The cross-phase evidence supports a negative/mixed account of the original TRIAGE claims, with a bounded positive shift-forgetting result. P10 keeps exploratory diagnostics separate from confirmatory evidence.

## P11 — related work, novelty, and naming audit

P11 performed a preliminary related-work and naming audit. It found substantial adjacent work in rational metareasoning, value of computation/information, knowledge gradient, IDS, MCTS, Bayes-adaptive planning, and multi-agent metareasoning. It also found a direct TRIAGE name collision in a 2026 arXiv preprint in a different LLM portfolio-planning domain.

Do not claim “first,” “novel,” or “state of the art” from the current audit. Describe the exact setting and implementation differences, verify every reference, and perform a fresh final literature search before submission. Independent human review, external benchmark validation, venue selection, and IP checks remain open.

---

# 5. Track A v3 — scientific revision and bounded interpretation

Track A v3 turns the original project record into a more defensible scientific account. It does not erase P9 failures. It clarifies decomposition assumptions, audits CRR, adds exploratory diagnostics, compares close prior work, and defines a claim boundary.

## 5.1 Main Track A question

Track A asks whether a decomposition between information-related regret and computation-related regret can guide computation allocation and decision routing in the tested synthetic Bayesian decision settings.

The registered tests give a mixed/negative answer:
- H1–H5 failed their primary gates.
- E6 supports exponential forgetting in the four tested synthetic shift regimes.
- Post-hoc analyses clarify estimator and signal behaviour but do not retroactively rescue preregistered hypotheses.

## 5.2 One-step exactness finding

The Track A v3 audit identified a source-level issue in the one-step Arena-N path: posterior-mean action values are available exactly from the posterior-mean response matrix. The rollout estimator in that path can therefore spend Monte Carlo effort estimating a quantity that can be calculated directly.

The exact B1 shortcut is valid for one-step posterior-predictive greedy selection in the audited model. It is not a general replacement for multi-step MCTS, full Bayes-adaptive planning, or unknown-transition planning.

This motivates Track B's focus on a testbed where delayed payoff and information-gathering genuinely require sequential planning.

## 5.3 CRR limitations

CRR is a ratio, not an absolute value-of-computation measure. It is scale-free, can be undefined at 0/0, and loses resolution at its boundaries. Its predictive association with quality-qualified savings failed in the registered positive direction. Reverse-sign/component correlations are post-hoc exploratory findings, not a corrected confirmatory hypothesis or universal law.

## 5.4 Related-work boundary

Track A's closest-work comparison highlights:
- BMPS (Callaway et al., 2018), a direct learned metareasoning/computation-allocation comparator;
- dynamic VOC (Sezener & Dayan, 2020), a close dynamic value-of-computation/MCTS comparator;
- Tuisov's metalevel MDP formalization;
- IDS and BAMCP as relevant information/planning comparators;
- real-time planning-budget and robust MCTS/certification work relevant to latency and stopping.

Track A did not include BMPS, dynamic VOC, canonical IDS, or an independent BAMCP implementation as fully faithful baselines. It cannot claim superiority over them.

---

# 6. Track B — full-scope follow-on study

## 6.1 Why Track B exists

Track A exposed a testbed-validity issue: in a one-step setting, exact posterior-mean greedy action values can remove the need for rollout computation. If the proposed method is intended to allocate computation for multi-step decisions, the new study must demonstrate a setting in which:
- immediate posterior-mean greedy is not sufficient;
- actions change persistent state;
- delayed rewards matter;
- information-gathering actions have a real observation model and future value;
- a correct exact oracle exists on small instances;
- posterior-sampled computation is evaluated without leaking the true latent parameter;
- the proposed method is compared with tuned depth-limited expectimax and relevant published baselines.

Track B is separately preregistered. It is not a re-analysis of P9 and does not reuse P9 seeds.

## 6.2 Research question

Does a decomposition-guided rule decide where to spend computation more effectively than named baselines in a genuinely sequential Bayesian decision problem with delayed rewards, persistent state, uncertain opponent parameters, and shared computation constraints?

## 6.3 Integrity rules

The Track B v2 master prompt requires:
- P0–P11 and Track A v3 remain read-only.
- Every number in reports and figures comes from saved outputs.
- Design and tuning use development seeds only.
- Confirmatory seeds are generated only at the freeze.
- Gate margins/tolerances are written before each gate.
- At most three documented redesigns per gate.
- A failed gate cannot be repaired by loosening its threshold.
- All methods receive the same documented tuning budget.
- Baselines without source fidelity are excluded and disclosed.
- Confirmatory chunks are one-shot, with interruption and seed-retirement rules.
- No unsupported novelty, state-of-the-art, or generality claims.
- AI-only review is never represented as independent human review.
- Every non-preregistered analysis is labelled exploratory.

## 6.4 Arena-Deep testbed

The planned Arena-Deep family is a finite-horizon Bayesian environment with:
- horizon ladder \(H\in\{4,8,16,32\}\);
- known state transitions;
- unknown opponent/context parameters with Dirichlet-style or explicitly specified conjugate posteriors;
- delayed-payoff investment actions;
- information-gathering/probe actions with a cost and an observation;
- a generative simulator parameterized by the true latent environment;
- heterogeneous agents differing in stake, prior concentration, horizon, and learning/update parameters;
- optional asynchronous readiness and deadlines for the multi-agent allocation branch;
- difficulty controls for horizon, delayed-payoff multiplier, stochasticity, and number of contexts.

The exact oracle must solve the exact semantics of Arena-Deep. T1's exact DP is a calibration asset, not automatically an Arena-Deep oracle unless a state/action/reward/observation isomorphism is established.

### Stateful Arena-Deep v2 prototype

The current Track B working branch contains a stateful Bayesian contextual-bandit core with:
- a probe action that incurs a cost and returns an observation;
- an investment action that incurs a cost and changes a persistent investment state;
- a harvest action whose reward depends on the persistent state and a stochastic outcome;
- a conjugate Beta-Bernoulli representation for the current binary-success response structure;
- an exact Bayes-adaptive DP for the implemented finite testbed;
- B1 posterior-mean greedy;
- depth-limited expectimax with a declared terminal evaluator;
- a posterior-sampled full-trajectory planner using private sampled-model continuations.

This is a prototype design, not evidence that Stage 1 has passed. Its policy class and semantics must be documented, tested, and matched to the registered G1 design.

## 6.5 Planner and baseline set

Track B calls for:
- B1 exact posterior-mean greedy;
- depth-\(d\) exact expectimax with a declared terminal evaluator;
- fixed-budget planners;
- proposed posterior-sampled full-trajectory planner with a stated contingent policy class;
- equal-split allocator;
- oracle marginal-value allocator (diagnostic upper bound, not a competitor);
- BMPS;
- dynamic VOC;
- canonical IDS;
- independent BAMCP implementation written without importing the B8 search logic;
- existing B8 only for continuity, labelled approximate BAMCP-style.

A method must not be called BMPS, dynamic VOC, IDS, or BAMCP merely because it resembles the paper at a high level. Each implementation needs a source-based fidelity note, tests, and correctness check. If fidelity cannot be established, exclude and disclose it.

## 6.6 Proposed Track B methods

### Stopping rule

Stop when expected marginal reduction in \(R_{\mathrm{comp}}\) per unit cost falls below the declared computation price. Report EVPI separately as a ceiling/diagnostic; extra simulations under an unchanged posterior do not reduce EVPI.

### Allocator

Allocate by expected marginal reduction in \(R_{\mathrm{comp}}\) per unit cost, subject to a minimum-share floor. Optional KG lookahead may be studied as a declared extension. The proposed Track B allocator must not place CRR directly in its index.

Report:
- per-agent and aggregate regret;
- Jain fairness index;
- minimum share;
- simulation count;
- end-to-end latency;
- deadline misses;
- budget utilization.

## 6.7 Track B gates

- **G0-AI:** definitions and AI-only adversarial review. No independent human review is claimed.
- **G1 necessity:** posterior-sampled full-trajectory planner must improve normalized decision regret by at least \(\delta_{nec}=0.02\) over both B1 and tuned depth-\(d\) expectimax on declared Arena-Deep cells, with paired seed-cluster confidence intervals excluding zero in the favorable direction.
- **G2 estimator calibration:** validate \(V_{BA}\), \(V_{PI}\), EVPI, and \(R_{\mathrm{comp}}\) against exact small-instance values; show numerical decomposition closure; measure error versus M; select tolerance from development curves before the gate.
- **G3 allocator headroom:** oracle marginal-value allocator must beat equal split by at least \(\delta_{head}=0.01\) normalized aggregate regret at equal simulation budget on a declared heterogeneous multi-agent suite.
- **G4 parity:** every included baseline has a source fidelity note, executable correctness check, and equal tuning budget.
- **G5 power/runtime/external benchmark feasibility:** target at least 0.80 power for the smallest effect of interest; measure end-to-end runtime; reserve at least 10% seeds; attempt microRTS first and FightingICE second under a strict feasibility cap.
- **G6 freeze integrity:** hash-bind preregistration, configs, code, seed manifests, reserve block, analysis, and environment; verify disjointness against all development/used/retired/P9/legacy roots; dry-run only on development seeds.

These margins are design thresholds, not observed effects. They must not be changed after gate outcomes are seen.

## 6.8 Track B hypotheses

- **TB-H1:** estimator validity on exact instances.
- **TB-H2:** stopping rule non-inferior to the best fixed-budget baseline while using fewer simulations.
- **TB-H3:** global allocator beats equal split at equal simulation budget for \(N\ge N_{\min}\).
- **TB-H4:** allocator advantage persists at equal end-to-end time.
- **TB-H5:** component associations, secondary.
- **TB-H6:** external-benchmark replication of TB-H2 only if an external environment passes feasibility and its own necessity gate.

Primary confirmatory family: TB-H2, TB-H3, TB-H4 with Holm correction. TB-H1 and necessity are validity checks. TB-H5 is secondary; TB-H6 is a separate family if built.

## 6.9 Track B status snapshot

The saved Track B state at the time of this dossier records:
- Stage 0 setup, archive verification, definitions v2, AI-only review, environment/dependency record, and seed-config guard complete.
- Original P0–P11 archive internal manifest: 417/417 files verified. Track A v3: 33/33 files verified. Originals remain read-only.
- Stage 1 implementation in progress.
- T1 exact-DP feasibility measurements: H=4, 715 states, 0.0012 s; H=8, 24,310 states, 0.1116 s; H=16, 2,042,975 states, 8.1721 s; H=32 timed out at 20 s, with combinatorial count-vector count 350,343,565. These are machine-specific smoke-test measurements.
- TrackB-local prototypes include Arena-Deep, full-trajectory estimator interfaces, exact evaluators, decomposition checks, and allocator helper functions. The saved state reports 11 focused tests passing at its latest recorded checkpoint.
- A stateful Arena-Deep v2 prototype and a v2 G1 gate specification/redesign log were added in the working tree. Pilot/redesign runs and chunked execution changes are recorded. Their final outcome must be taken from the latest saved result/checkpoint files and logs, not inferred from earlier pilots.
- The earlier response-game pilot is explicitly not eligible as formal G1 because it lacked persistent state, probe actions, and delayed rewards.
- **G1 is not certified as passed.** The current `gate_spec.md`, `docs/Stage1_redesign_log.md`, and latest result/checkpoint must be reconciled before reporting the final status.
- G2–G6 are not complete in the saved state. No confirmatory seed manifest or confirmatory outcomes are recorded.
- No P9 seeds/raw results or P0–P11/Track A files have been modified or replayed.

This is a writing snapshot, not a replacement for the live `TrackB/STATE.md`. On Track B completion, replace this section with the final gate ledger, run index, output hashes, and registered results.

## 6.10 Track B result slots for the final paper

| Required result | Authoritative record | Status in this dossier |
|---|---|---|
| G1 planner vs B1 | Saved G1 result and gate report | Pending final reconciliation |
| G1 planner vs expectimax | Saved G1 result and gate report | Pending final reconciliation |
| G2 estimator error versus M | Stage 2 saved calibration outputs | Not complete |
| G2 decomposition closure | Stage 2 exact/Monte Carlo outputs | Not complete |
| Reference-planner convergence ladder | Stage 2 benchmark outputs | Not complete |
| BMPS/dynamic VOC/IDS/independent BAMCP fidelity | `docs/baseline_fidelity.md` and tests | Not complete |
| G3 oracle headroom | G3 saved development outputs | Not complete |
| G4 tuning parity | `docs/tuning_audit.md` | Not complete |
| G5 power and runtime | `docs/power_analysis.md`, `docs/runtime_benchmark.md` | Not complete |
| External benchmark | Feasibility report or TB-H6 outputs | Not complete |
| Freeze hashes and confirmatory manifest | `prereg/freeze_integrity.json` | Not complete |
| Confirmatory outcomes | `results/trackB/confirmatory/RUN_INDEX.json` | Not complete |

Do not turn these slots into positive findings. A polished integrated paper can report negative or mixed Track B outcomes.

---

# 7. Integrated paper architecture after Track B is complete

The eventual paper should not present the tracks as one continuous confirmatory experiment. A defensible structure is:

1. Title and abstract: describe decomposition-guided computation allocation in Bayesian multi-step decision problems; identify Track A as the initial registered study and Track B as a separately preregistered follow-on.
2. Introduction: motivate model uncertainty versus computation error; frame the gap as a question, not a firstness claim.
3. Related work: rational metareasoning, VOC/KG, IDS, BAMCP, BMPS, dynamic VOC, real-time planning, robust MCTS, and multi-agent allocation.
4. Formal framework: define exact estimands and assumptions; include Track A's conditional-independence limitation and Track B's joint posterior-sampling formulation.
5. Track A methods and preregistration: T1, Arena-N, P8 freeze, E1–E7, seed handling, and baselines.
6. Track A results: all H1–H5 failures and E6 bounded positive finding.
7. Track A audit: one-step exact B1 shortcut, CRR limitations, missing baselines, and rationale for deeper testbed.
8. Track B methods: Arena-Deep, exact oracle, planners, estimator, stopping rule, allocator, baselines, power, and preregistration.
9. Track B results: populate only after completion; report gates and hypotheses exactly as registered.
10. Cross-track discussion: state what Track B resolves and what it does not. Track B cannot retroactively make Track A hypotheses pass.
11. Limitations: synthetic environments, AI-only review unless human review occurs, reference-relative quantities, excluded baselines, external benchmark availability, hardware/runtime limitations, amendments.
12. Conclusion: bounded evidence only.

Possible working title:

**“Separating Information and Computation Limits in Bayesian Planning: A Preregistered Evaluation of Decision Routing and Shared-Budget Allocation”**

Alternative:

**“When Is More Computation Worth It? Evaluating Information- and Computation-Aware Planning Under Shared Budgets”**

Neither title is a novelty claim.

---

# 8. Cross-track interpretation

## 8.1 What P0–P11 and Track A establish

The completed record establishes that:
- a synthetic Bayesian decision and allocation research environment was implemented;
- T1 exact DP provides a small-instance oracle for its own semantics;
- Arena-N provides an asynchronous shared-budget synthetic testbed;
- THINK, PROBE, allocation, forgetting, and evaluation pipelines were implemented and tested;
- P8 preregistration freeze and P9 confirmatory execution were completed with integrity records;
- all five original registered primary hypotheses failed;
- exponential forgetting at \(\lambda=0.90\) improved cumulative regret in four tested synthetic shift regimes;
- one-step Arena-N posterior-mean greedy values can be exact, limiting the role of rollout computation in that path;
- the CRR predictive-index hypothesis failed in its registered positive direction;
- close prior work and missing baselines prevent broad novelty or superiority claims.

## 8.2 What Track B is designed to test

Track B is designed to test:
- whether multi-step computation is genuinely necessary in a stateful environment;
- whether a posterior-sampled full-trajectory planner improves over B1 and tuned expectimax;
- whether EVPI and computational-regret estimators calibrate against exact Bayes-adaptive values;
- whether a stopping rule can preserve decision quality with fewer simulations;
- whether a marginal-computation-value allocator has oracle headroom and can outperform equal split at equal simulations and equal time;
- whether results transfer to a controllable external benchmark.

These are research objectives, not findings until the gates and registered experiments finish.

## 8.3 What positive Track B results would and would not mean

If Track B's gates and primary hypotheses pass, the paper could make a bounded claim that the proposed method worked on the tested Arena-Deep design and any successfully completed external benchmark, under the declared estimands, baselines, tuning budgets, and compute constraints.

It would not automatically establish:
- general superiority over all metareasoning or MCTS methods;
- broad generalization to real opponents or all games;
- a universal CRR law;
- state-of-the-art performance;
- novelty of the regret-decomposition identity;
- superiority on hardware or environments not tested.

If Track B is mixed or negative, report that result. A validated negative result can still be scientifically useful if the testbed, estimator, and protocol are sound.

---

# 9. Evidence ledger and publication readiness

## 9.1 Confirmatory versus exploratory

**Confirmatory P9:** E1–E7 outputs under the P8 frozen protocol and documented amendments. H1–H5 primary gates failed. E6 forgetting is a preregistered bounded positive finding.

**Exploratory/post-hoc Track A:** one-step B1 source audit, reverse-sign CRR/component associations, Arena-N estimator scaling diagnostic, allocator descriptive analyses, and analyses not registered in the primary protocol. Keep these labelled exploratory.

**Track B:** development pilots and redesigns are not confirmatory. No confirmatory result should be described until Track B Stage 5 freeze and Stage 6 one-shot execution are complete. Current status must be read from `TrackB/STATE.md`, `gate_spec.md`, run logs, result files, and hashes.

## 9.2 Track A claim chart

# Track A claim-to-evidence chart

| Proposed claim | Evidence | Status | Boundary / wording allowed |
|---|---|---|---|
| All five preregistered hypotheses failed | Frozen P9/P10 confirmatory reports and claim ledger | Confirmatory negative result | State exactly for the registered testbeds, estimands and thresholds. Do not imply universal failure. |
| In the one-step THINK/allocator path, rollout sampling estimates a quantity available from posterior means | Source code in `allocator.py`, `triage_policy.py`, `baselines.py`; independent synthetic diagnostic | Source-level fact + exploratory illustration | Restrict to one-step posterior-predictive selection. Does not cover B0/B3 multi-step MCTS or general unknown transition models. |
| Exact B1 would remove some portion of E2/E3/E5 reported gaps | Decision-level posterior states absent from archived results | Not estimable | Do not state a percentage or imply a P9 re-analysis. |
| Exact posterior-mean greedy has zero R_comp in the one-step model | Definition of R_comp and exact posterior-mean Q calculation | Algebraic/source-level within-model result | Zero Monte Carlo rollouts, not zero CPU time. No equal-wall-clock claim. |
| CRR predicted quality-qualified savings in the preregistered positive direction | Registered H5 gate and held-out result | Confirmatory fail | Preserve registered threshold +0.60 and negative observed estimate. |
| Reverse-sign CRR and R_comp component correlations | P10 held-out CSV, post-hoc bootstrap analysis | Exploratory/post-hoc | Association only; no causal claim; do not rewrite registered H5. |
| Arena-N EVPI estimator RMSE approximately follows M^-1/2 | Fresh synthetic posterior states; randomized Sobol quadrature reference | Exploratory/post-hoc | Arena-N only; not a pass of T1/E1 H1. Numerical quadrature, not symbolic exact oracle. |
| Exponential forgetting helps under four tested synthetic shift regimes | E6 preregistered results | Confirmatory bounded support | Standard mechanism; do not claim novelty or broad real-world generalization. |
| AETHER/this framework is novel or state of the art | No completed novelty search and independent expert review pending | Unsupported | Do not make this claim. |


## v3 technical qualifications

- Proposition 1 is conditional on computation randomness being independent of the latent model parameter given observed data; posterior-sampled action selection may violate this condition.
- The reverse H5 direction is a theory-motivated post-hoc interpretation, not a universal law or a corrected confirmatory hypothesis.
- The expanded literature review identifies BMPS and dynamic VOC as missing close baselines; no comparative superiority claim is allowed.


## 9.3 Track A publication-readiness assessment

# Track A publication-readiness assessment — v3

**Status:** substantially completed internal research revision; not submission-ready and not fully closed pending external human review and author-supplied declarations.

## Completed
- [x] R1: archived E2/E3/E5 schema inspected; original B1 reconstruction documented as not estimable; independent synthetic-state diagnostic kept exploratory.
- [x] R2: budget figure, exact B1 reference and posterior-bootstrap intervals.
- [x] R5: original H5 positive-direction confirmatory failure retained; post-hoc sign/component/partial-rank/degeneracy analyses labelled exploratory.
- [x] R6: Arena-N estimator scaling checked against randomized Sobol numerical reference; separated from T1/E1 H1.
- [x] Bibliographic metadata for [2], [15], [20] resolved using institutional/proceedings/author records; see reference_verification.tsv.
- [x] Full-text comparative review notes for the six closest works [3], [6], [13], [14], [17], [18] prepared; Section 2 rewritten with distinctions and missing-baseline caveats.
- [x] AI adversarial technical review completed; Proposition 1 assumptions and posterior-sampling boundary clarified in v3.
- [x] Updated BibTeX, claim chart, revision log and integrity documentation.
- [x] P9 results, seed ledger, preregistration and original Track A v1/v2 artifacts retained unchanged in archive lineage.

## Outstanding — cannot be honestly completed by the assistant alone
- [ ] Independent human expert review of regret definitions, Proposition 1, CRR and H5. AI adversarial review is not a substitute.
- [ ] Author names and affiliations.
- [ ] Funding and conflict-of-interest declarations.
- [ ] Confirm AI-use statement matches all authors' actual use and target venue policy.
- [ ] Author approval of public code/data release and university/IP policy.
- [ ] Select a target venue, then check its official scope, null-results policy, page limit, review model, indexing, template and dates.
- [ ] Final copyedit and reference style conversion for that venue.

## Claim boundary
The evidence supports a disclosed preregistered negative result in two synthetic testbeds, bounded shift-forgetting support, and separately labelled post-hoc diagnostics. It does not establish superiority, novelty, generalization to external environments, causal validity of the H5 component correlations, or that exact greedy dominates multi-step planning.


## 9.4 Track A adversarial technical review

# Track A v3 — adversarial technical review

Date: 30 November 2026. Reviewer type: AI-assisted independent-style critical pass over the supplied manuscript and primary-source literature. **This is not an independent human expert review.** It is not represented as external peer review.

## A. Regret decomposition / Proposition 1

**Finding: algebraically valid only with an explicit conditional-independence and averaging statement.** The v2 notation wrote `R_comp(a_c)` as if the selected action were fixed while also allowing a random computation policy. The v3 statement conditions on observed data D, explicitly averages over computation randomness ξ, and requires ξ ⟂ θ | D. Under that condition, the add-and-subtract identity is valid.

**Critical boundary:** if a planner draws a posterior parameter θ and uses that same draw to select its action, then the selected action is generally dependent on θ conditional on D. The v2 proposition cannot simply be carried over to posterior-sampling/Bayesian-adaptive planning. The manuscript now states this limitation. Any future full-trajectory method must derive its own joint decomposition before claiming this identity.

**Terminology:** EVPI(D) is a posterior expectation, not a random variable indexed by a single θ. v3 removes the misleading subscript in the definition.

## B. CRR convention

**Finding: ratio is mathematically bounded only when its denominator is positive.** With nonnegative EVPI and R_comp, CRR lies in [0,1] when EVPI + R_comp > 0. If both are zero, CRR is undefined; it must be represented as NA/status, not coerced to 0 or 1. At either boundary it loses resolution and is scale-free. These properties make it a weak sole allocation signal. Track A retains the original registered H5 outcome and does not reframe the reverse-sign correlation as confirmatory.

## C. H5 direction

**Finding: the proposed post-hoc sign is plausible but not a theorem.** Given CRR = R_comp/(R_comp+EVPI), a lower CRR indicates a smaller computation-regret share; this can be consistent with greater quality-preserving compute savings. However, savings also depend on the allocator, cost model, policy quality constraint, regime mix and estimator error. The sign cannot be inferred as a universal monotonic law from the ratio definition alone. v3 should describe the reverse direction as a theory-motivated post-hoc hypothesis, not as a corrected confirmatory hypothesis. The registered H5 positive-direction failure remains unchanged.

## D. Claims and estimands

1. The decomposition is an identity under stated assumptions, not a new theorem or novelty claim.
2. R_comp is defined relative to the Bayes action under the posterior predictive values. It is not automatically the same as every implementation's empirical rollout regret unless the action distribution and expectation are aligned.
3. “Zero simulations” for exact B1 does not mean zero computational cost. Equal-wall-clock comparison is absent.
4. The B1 synthetic-state diagnostic cannot quantify the original E2/E3/E5 treatment gaps because archived decision-level posterior states are absent.
5. H5 component correlations are post-hoc associations; no causal allocator claim follows.
6. Arena-N Sobol quadrature is a numerical reference with estimated error, not a symbolic exact oracle and not evidence that T1 H1 passed.

## E. Literature positioning

The six closest works are not all equivalent baselines. BMPS [3] and Sezener & Dayan [6] are especially close algorithmic/metareasoning comparators; Tuisov [13] is a broad theoretical formulation; Muppidi et al. [17] make real-time delay explicit; Massas & Indelman [18] target robust certification; Al Nazi & Dipta [14] share prospective portfolio allocation but in a different LLM task setting. Goodman & Lucas [15] and Sezener [20] are additional directly relevant papers. The v3 literature section now states the missing baseline limitation explicitly.

## F. Required author/expert decisions

- Have a human researcher with expertise in Bayesian decision theory or metareasoning verify the conditional-independence condition and the intended estimand.
- Decide whether all future AETHER planners will satisfy ξ ⟂ θ | D. If not, derive a generalized decomposition.
- Confirm the exact authors' AI-use disclosure, funding, conflicts, affiliations and data/code release permissions.
- Check final citation style against the selected venue.

## Verdict

The Track A v3 technical framing is clearer and more defensible than v2. No mathematical counterexample to the explicitly conditioned identity was identified. The main substantive risk is extending that identity to posterior-sampled or adaptive planners without satisfying the independence assumption. External human review remains outstanding; therefore Track A is not declared fully closed or submission-ready.


## 9.5 Track A closest-work comparison

# Track A v3 — closest related-work comparison

Review date: 30 November 2026. Scope: six closest works explicitly named by the independent review. This is a focused literature comparison, not an exhaustive systematic review.

| Work | Core problem and method | Main relevance to AETHER | Material difference / implication |
|---|---|---|---|
| Callaway et al. (2018), BMPS [3] | Learns a metalevel computation-selection policy from VOI1, VPI and subset-VPI features; evaluates stopping, allocating across options and planning; includes emergency-management application and metareasoning overhead. | Directly relevant learned metareasoning/allocation baseline. | AETHER did not include BMPS. Track A cannot claim comparative superiority; any future benchmark must include BMPS or explain a technically justified substitute. |
| Sezener & Dayan (2020) [6] | Explicit static and dynamic VOC in MCTS; dynamic treatment accounts for future computations and later actions; reports competitive planning results. | Closest VOC/MCTS comparison; exposes limitations of purely myopic KG/batch stopping. | AETHER's current R_comp/EVPI split is a diagnostic decomposition, not a replacement VOC theory. Compare estimands and action-value update assumptions explicitly. |
| Tuisov (2026) [13] | Terminally evaluated computation allocation as a metalevel MDP; Bellman equations for fixed/priced budgets and exact certification; links simple-regret VOC to knowledge gradient. | Very close general computation-allocation formalization. | Tuisov's framework excludes intermediate object-level rewards in its terminal-evaluation scope; AETHER's repeated interactive setting differs, but shared-budget allocation alone is not a novel distinction. Must discuss whether AETHER can be recast as a terminal objective over an episode. |
| Al Nazi & Dipta (2026), TRIAGE [14] | Prospective LLM portfolio planning: task selection, ordering and per-task token allocation before execution; normalized against random and oracle plans. | Similar high-level prospective shared-resource allocation and naming collision. | Domain, resource unit and execution semantics differ: LLM solvability/cost and token budgets versus opponent-model planning and simulation budgets. Avoid implying equivalence; descriptive paper title is appropriate. |
| Muppidi et al. (2026) [17] | State-dependent planning-budget gating in variable-delay real-time RL; environment advances while agent deliberates; tested across real-time games and cross-GPU setup. | Highlights wall-clock/latency as a real decision cost, not just simulation count. | AETHER's E3 equal-time measure only measured allocator-call time, not full decision delay or environment evolution. This is a clear limitation, not a claim of distinction. |
| Massas & Indelman (2026) [18] | Robust MCTS with deterministic anytime bounds on unsampled trajectory contributions; root-action certification and policy evaluation under transition uncertainty. | Relevant alternative stopping/certification mechanism in costly search. | Objective is robust MDP value certification under uncertainty sets, not posterior expected EVPI/R_comp. Could be a baseline only if uncertainty assumptions and benchmark match. |

## Additional relevant close work

- Goodman & Lucas (2020) [15] compare MCTS and rolling-horizon evolutionary search under varying opponent-model accuracy in a simplified RTS game. They find different sensitivity to opponent-model error and show that modelling opponent actions inside MCTS can be more robust than supplying an inaccurate explicit model. This supports careful joint treatment of model uncertainty and search, but does not study shared computation allocation.
- Sezener (2018) [20] is a master's thesis, not a standalone peer-reviewed conference paper. It develops static/dynamic VOC in MDP planning and VOC-guided MCTS; cite it as a thesis/preprint record and cite the later peer-reviewed Sezener & Dayan paper [6] for the UAI publication.

## Manuscript changes

Section 2 of `TrackA_Manuscript_Draft_v3.md` now explains the objectives, methods, overlap and limitations of each close work. It explicitly acknowledges missing BMPS, dynamic VOC, canonical IDS and independent BAMCP comparisons. No novelty or superiority claim is added.

## Sources consulted

- Callaway et al., UAI 2018 full proceedings PDF: https://www.auai.org/uai2018/proceedings/papers/269.pdf
- Sezener & Dayan, PMLR 124 paper page: https://proceedings.mlr.press/v124/sezener20a.html
- Tuisov, arXiv:2607.27871: https://arxiv.org/abs/2607.27871
- Al Nazi & Dipta, arXiv:2605.13414: https://arxiv.org/abs/2605.13414
- Muppidi et al., arXiv:2606.26463: https://arxiv.org/abs/2606.26463
- Massas & Indelman, arXiv:2610.15461: https://arxiv.org/abs/2610.15461
- Goodman & Lucas, arXiv:2006.08659 and author institutional record: https://arxiv.org/abs/2006.08659 ; https://www.seresearch.qmul.ac.uk/cmai/people/slucas
- Sezener, arXiv thesis record and author CV: https://arxiv.org/abs/1811.03035 ; https://cargo.erensezener.com/Sezener-Resume.pdf


---

# Appendix A — Complete approved TRIAGE master plan (source reproduction)

The following is the full approved source master plan preserved in the read-only P0–P11 archive. Its original dated status snapshot is historical; later status reports above are the implementation/evidence updates.

# TRIAGE: Think, Probe, or Act
## Decomposing decision regret into compute-reducible and information-reducible parts for shared-budget planning

**Document version:** 1.0 | **Prepared:** 27 November 2026 | **Supersedes the research framing of:** AUPA-Boss handbook v1.0 (the Unity boss fight becomes an optional demo, not the testbed)
**Purpose:** One self-contained master plan and handoff for an AI coding/research assistant (ChatGPT). Read all of it before writing code.

---

## 0. Instructions for the AI assistant (read first)

You are my research-engineering partner. I am a B.Tech AI/ML student. Be direct and practical, explain things plainly, and give complete runnable code.

**Hard rules**
1. **Never invent results, numbers, citations, DOIs or page ranges.** If you are not certain a reference exists, label it `UNVERIFIED` and tell me to check it.
2. **Never write "first", "novel" or "state of the art" in any draft** unless I confirm a completed novelty search (Section 2). Use "to the best of our knowledge, we did not find...".
3. **Work in the order of Section 10.** Do not skip an acceptance gate. After each phase, show me test output and wait for my go-ahead.
4. **No tuning on test data.** Dev seeds and test seeds are separate and frozen (Section 8).
5. **Stop and ask me before** changing a hypothesis, a metric, an environment rule, the non-inferiority margin, or any frozen protocol item.
6. Everything must be **deterministic given a seed**. Every result must trace to a config, a seed list and a commit hash.
7. If something in this plan is wrong, ambiguous or infeasible, say so and propose a fix. Do not silently work around it.

**Current status:** Nothing is implemented. No results exist. This file is a plan.

---

## 1. The project in one minute

Planning agents (for example MCTS-based NPCs, controllers, or assistants) waste computation when they keep "thinking" about a decision that more thinking cannot improve. There are two different reasons a decision can be uncertain:

- **Compute-reducible:** the agent has not simulated enough to tell which action is best, given what it believes about its opponent. More rollouts help.
- **Information-reducible:** the agent does not know enough about the opponent. More rollouts cannot help. Only new observations can, and a deliberate *probe* action can gather them.

**TRIAGE** is a decision-theoretic framework that, for every decision, estimates the expected regret in each category, then routes to one of three moves:

- **THINK:** run more simulations (only while compute-reducible regret is worth its cost).
- **PROBE:** take an action chosen partly to reveal the opponent's behaviour.
- **ACT:** commit to the current best action.

With many agents sharing one compute budget, TRIAGE also allocates simulations **across agents** by expected benefit per unit cost.

**Core identity (elementary decision theory, used here as a diagnostic):**
```
Regret(chosen action a_c, vs. a clairvoyant who knows the opponent model θ)
   = EVPI_θ  +  R_comp(a_c)
     \_____/     \________/
   only information   compute can
   can reduce it      drive it to 0
```
The project's value is in (a) estimating both terms cheaply from one rollout table, (b) using them to stop, allocate and probe, and (c) showing empirically *when* this pays off.

---

## 2. Honest novelty statement and the Novelty Defense Protocol

### 2.1 What can and cannot be promised
No plan can guarantee "no clash with any existing work". New papers appear monthly. This plan is built to be **clash-resistant**, not clash-proof:
- Claims are narrow and precisely defined (Section 3).
- Contributions are layered, so the paper survives if any one layer is found to overlap (Section 13).
- A formal search protocol with a dated record is part of the deliverables.

### 2.2 Known adjacent work (all must be read and compared; mark UNVERIFIED until checked)
The ideas below are close to parts of this plan. Do not claim these parts as new.

| Area | Adjacent work found (verify details) | What it overlaps |
|---|---|---|
| Value of computation in MCTS | Hay, Russell, Tolpin, Shimony 2012 (UAI); Tolpin & Shimony 2012 (AAAI); Sezener & Dayan 2020 (UAI); Sezener thesis 2018 (arXiv 1811.03035); Lin, Kolobov, Kamar, Horvitz 2015 (arXiv 1505.00399) | THINK stage. The thesis separates "empirical" from "computational" uncertainty conceptually. |
| Knowledge gradient | Frazier, Powell, Dayanik 2008 | The VOC index formula used in THINK. |
| Fixed-budget root selection | Karnin, Koren, Somekh 2013 (Sequential Halving) | Strong baseline. |
| Bayes-adaptive planning | Guez, Silver, Dayan 2012 (BAMCP) | Exploration of model uncertainty inside search. Overlaps PROBE. |
| Information-directed exploration | Russo & Van Roy 2014 (IDS) | Overlaps PROBE. |
| Certificate-style early stopping | "Scalable Robust MCTS with Anytime Deterministic Optimality Guarantees" (arXiv 2610.15461, Oct 2026); Online POMDP planning with anytime deterministic guarantees (arXiv 2310.01791) | Stopping when the best action is certified. |
| Learned compute budgets | "Finding the Time to Think: Learning Planning Budgets in Real-Time RL" (arXiv 2606.26463) | Adaptive per-state budgets. |
| Dynamic simulation allocation | ED-MCTS dynamic resource allocation (arXiv 2607.13007) | Confidence-based allocation across determinizations. |
| Opponent modelling + MCTS | Uriarte & Ontañón 2016; Kim & Kim 2017; Goodman & Lucas 2020 (arXiv 2006.08659); "Planning with Quantized Opponent Models" (Yu, Su, Lu; preprint, venue UNVERIFIED) | Posterior sampling of opponent types inside rollouts. |
| Uncertainty in MCTS | Kohankhaki et al. 2024 (AAAI); Bayesian MCTS (arXiv 2406.02103) | Uncertainty-aware search. |
| Epistemic vs aleatoric theory | Bickford Smith et al. 2025 (ICML, "Rethinking aleatoric and epistemic uncertainty"); Young 2026 (arXiv 2606.12646) | The conceptual split itself is well studied. |
| Ask vs act for LLM agents | "Value of Information: A Framework for Human-Agent Communication" (ACL 2026, arXiv 2601.06407); REVOIR (arXiv 2609.37588) | Same VOI logic in dialogue. High clash risk if we move there. |
| Shared budgets (LLM) | R³-Bench (arXiv 2608.16033); FutureWeaver (arXiv 2512.11213) | Shared compute across tasks, but not MCTS with opponent-model uncertainty. |

### 2.3 Where overlap risk is highest and lowest (my assessment, to be tested)
- **Highest risk:** C5 (PROBE) because Bayes-adaptive planning and IDS already handle exploration. The only defensible angle is "a cheap meta-level myopic rule computed from the same rollout table", and it must be compared against BAMCP.
- **Medium risk:** C3 (THINK with decomposition-aware stopping).
- **Most likely open (still to be verified):** C1 (the diagnostic and its measurement), C2 (single-table estimator), C4 (global allocation across agents under opponent-model uncertainty), C6 (a predictive index for when adaptive allocation pays).

### 2.4 Novelty Defense Protocol (mandatory deliverable)
1. **Claim chart.** Maintain `novelty/claim_chart.md`: one row per claim C1-C6, columns: claim text, nearest 5 papers found, exact difference, verdict (OVERLAP / PARTIAL / NO MATCH FOUND), date checked.
2. **Search log.** `novelty/search_log.csv`: date, database, exact query, number of results screened, notable hits. Databases: arXiv, Semantic Scholar, Google Scholar, DBLP, ACM DL, IEEE Xplore, AAAI/IJCAI/AAMAS/UAI/NeurIPS/ICML/AIIDE/CoG proceedings.
3. **Query families (minimum):** "value of computation" + MCTS/opponent; "knowledge gradient" + MCTS; "regret decomposition" + "model uncertainty" + planning; "EVPI" + opponent model; "shared compute budget" + planning agents; "Bayes-adaptive" + "compute"; "think or explore"; "metareasoning" + "exploration"; "compute-reducible"; "adaptive budget" + "opponent modelling".
4. **Alerts.** Set arXiv and Semantic Scholar alerts for those queries from Day 1.
5. **Final re-check:** repeat all queries within 7 days before submission. Log it.
6. **Red-team:** ask one faculty member or senior researcher to try to find prior art for C1-C6.
7. **Language rule:** Write "we did not find prior work that..." with a pointer to the search appendix. Never "first".

---

## 3. Research questions, claims and hypotheses

### 3.1 Contributions (claims)
- **C1 Diagnostic.** The Compute Reducibility Ratio (CRR): the share of a decision's expected regret that more computation could remove (Section 4.2).
- **C2 Estimator.** A split-sample, sample-based estimator of EVPI_θ and R_comp from one (posterior sample × action) rollout table, validated against exact and oracle values.
- **C3 Think router.** A stopping rule that halts computation when the remaining ambiguity is mostly model-driven, not only when value estimates are tight.
- **C4 Global allocator.** An index policy that allocates a shared simulation budget across N agents by value of computation per unit cost.
- **C5 Probe rule.** A myopic rule that probes when reuse-weighted reduction in EVPI_θ exceeds the immediate cost of probing.
- **C6 Predictive index.** CRR statistics measured in a cheap pilot predict how much adaptive allocation will save in a held-out regime.

### 3.2 Research questions
- RQ1: Do the estimated EVPI_θ and R_comp match ground truth, and does only R_comp fall as budget rises?
- RQ2: Does decomposition-aware stopping save computation versus fixed-budget and published-style baselines at equal decision quality?
- RQ3: Does global allocation beat equal split and per-agent adaptive allocation as N grows?
- RQ4: Does probing reduce regret under opponent change, and how close is TRIAGE to exact Bayes-optimal play in small games?
- RQ5: Can pilot CRR statistics predict where adaptive allocation pays off?

### 3.3 Hypotheses (frozen before test runs; all may fail)
- **H1:** In T1 (exact oracle), the estimator error of EVPI_θ is below a pre-set tolerance, and EVPI_θ is flat in rollout budget while R_comp decays.
- **H2:** TRIAGE-THINK reaches decision quality within margin δ of the fixed high-budget reference using fewer simulations than Sequential Halving, KG-only and entropy-threshold baselines. (Non-inferiority claim.)
- **H3:** At equal total budget, the global allocator achieves lower mean regret than equal split, and the gap grows with N.
- **H4:** Under opponent-policy shift, TRIAGE with probing has lower cumulative regret than TRIAGE without probing; in T1 its regret is within ε of the exact Bayes-optimal policy.
- **H5:** Across ≥ 100 regimes, Spearman correlation between pilot CRR and realised savings is ≥ 0.6 on held-out regimes.

Negative or mixed findings must be reported in full.

---

## 4. Formal framework

### 4.1 Setting
- Agent has action set A. At decision state s it faces an opponent whose next-action distribution depends on a **context** x(s, history) and **on the agent's own recent actions** (reactive opponent).
- Opponent model: for each context x, `θ_x ~ Dirichlet(α_x)` over opponent actions K. Posterior after counts n: `Dirichlet(α_x + n_x)`.
- **Forgetting:** counts are discounted, `n ← λ·n + 1[observed]`, with λ ∈ (0,1] (effective memory 1/(1−λ)). Optional Bayesian online changepoint detection (Adams & MacKay 2007) as an ablation.
- Simulator `f(s, a, b) → (s', r)` is a pure function (deterministic given seed). Opponent responses inside rollouts are sampled from the posterior sample θ^(m).
- **Critical design rule:** feedback must depend on the agent's own action. If the opponent's action is observed regardless of what the agent does, probing has no value and C5 is untestable.

### 4.2 Regret decomposition (C1)
Let `Q_a(θ)` be the true expected return of root action a under opponent model θ (followed by a fixed good continuation policy). Define:
```
Q̄_a        = E_θ[ Q_a(θ) ]                 posterior-predictive value
a_B        = argmax_a Q̄_a                  Bayes action (what a perfect computer would pick)
EVPI_θ     = E_θ[ max_a Q_a(θ) ] − max_a Q̄_a   ≥ 0   (value of knowing the opponent exactly)
R_comp(a_c)= Q̄_{a_B} − Q̄_{a_c}            ≥ 0   (regret from choosing a_c instead of a_B)

Total regret of a_c vs a clairvoyant:  E_θ[max_a Q_a(θ)] − Q̄_{a_c} = EVPI_θ + R_comp(a_c)
```
- Compute can drive R_comp → 0 but **cannot** change EVPI_θ (it depends only on the posterior).
- **CRR at a decision** = `R̂_comp / (R̂_comp + EVPI_θ)` evaluated at the minimum batch (before extra thinking). Low CRR means more compute is wasted here.
- Note: this identity is elementary. The claim is its estimation, use and empirical validation, not the algebra.

### 4.3 The rollout table and estimators (C2)
Per decision:
1. Draw M posterior samples `θ^(1..M)` once (common random numbers across actions; default M = 16).
2. Maintain a table `Q̂[a, m]` with counts `n[a, m]` and sample variances `s2[a, m]`. Each rollout: pick (a, m), play a, then continue with a rollout policy while sampling opponent responses from `θ^(m)`.
3. Posterior-predictive estimate: `Q̄_a = (1/M) Σ_m Q̂[a,m]`.
4. Monte Carlo variance of `Q̄_a`: `V_mc(a) = (1/M²) Σ_m s2[a,m] / n[a,m]`.
5. **Split-sample EVPI (required):** plug-in `mean_m max_a Q̂[a,m] − max_a Q̄_a` is biased upward by noise. Use two independent halves of rollouts: choose the argmax on half A, evaluate on half B (and swap, then average). Validate the bias against exact values in T1.
6. **R̂_comp (selection regret due to MC noise):** simulate `Q_a ~ Normal(Q̄_a, V_mc(a))` (e.g. 200 draws), compute `E[max_a Q_a] − E[Q_{argmax_a Q̄_a}]`.
7. **Knowledge gradient** for action a after a batch of b more rollouts: with `σ̃_a² = V_mc(a) − V_mc'(a)` (variance reduction from the batch) and `f(z) = zΦ(z) + φ(z)`:
```
KG_a = σ̃_a · f( − |Q̄_a − max_{a'≠a} Q̄_{a'}| / σ̃_a )
THINK index = max_a KG_a / cost(b)
```

### 4.4 Probe value from the same table (C5)
After probing with action p in context x and observing opponent response b, the posterior over θ is reweighted: `w_m^{(b)} ∝ θ^(m)_{x,b}` (self-normalised importance weights on the existing samples; zero extra rollouts). Then:
```
Q̄_a^{(b)}      = Σ_m w_m^{(b)} Q̂[a,m]
EVPI_post(p,b)  = Σ_m w_m^{(b)} max_a Q̂[a,m] − max_a Q̄_a^{(b)}       (use split-sample version)
ΔEVPI(p)        = EVPI_θ − E_b[ EVPI_post(p,b) ]                       (b ~ posterior predictive)
Immediate cost  Δ_p = Q̄_{a_B} − Q̄_p
PROBE value(p)  = H_eff · ΔEVPI(p) − Δ_p
```
- `H_eff` = expected number of future decisions that will reuse what is learned (context reuse proxy). Default: remaining expected decisions × empirical frequency of context x, capped. Treat as a parameter; run a sensitivity study.
- Report the importance-sampling effective sample size (ESS). If ESS < M/4, draw fresh samples from the conjugate update and recompute.
- This is a **heuristic myopic approximation**. Validate it against the exact Bayes-optimal policy in T1 and against BAMCP.

### 4.5 Decision algorithm (single agent)
```text
DECIDE(s, posterior P, handle to budget):
    Θ ← M samples from P
    initialise table with m0 rollouts per (a, m) cell
    repeat:
        compute Q̄, V_mc, KG_a, THINK index, R̂_comp, EVPI_θ(split-sample)
        if THINK index > λ_c and budget left and before deadline:
            run one batch on argmax-KG action (and its closest competitor); continue
        else: break
    a_B ← argmax_a Q̄_a
    p*  ← argmax_p PROBE value(p)
    if PROBE value(p*) > 0: execute p*   (reason = PROBE)
    else:                   execute a_B  (reason = ACT)
    log: Q̄, V_mc, EVPI_θ, R̂_comp, CRR, KG, sims used, ESS, reason, latency
```
`λ_c` is the compute price. Two modes: (i) **cost-penalised** (minimise compute subject to quality within δ), (ii) **budget-constrained** (maximise quality within a hard simulation budget).

### 4.6 Global allocator across N agents (C4)
```text
ALLOCATE(agents needing a decision this tick, tick budget B):
    give each agent its minimum batch (cost counted); if B is too small, serve by urgency
    and let the rest fall back to their cached plan or a greedy action (log deadline miss)
    heap ← {(THINK index of agent, agent)}
    while B > 0 and heap not empty:
        pop agent with highest index; run one batch; B -= cost
        recompute its index; push back (if index > λ_c in cost-penalised mode)
    each agent then routes PROBE/ACT as in 4.5
```
Baselines for allocation: equal split; proportional to predictive entropy; per-agent adaptive with an equal budget share (local VOC); round-robin.

---

## 5. Testbeds

### T1 Exact-oracle repeated games (validation testbed)
- Small repeated game, 3×3 stage payoff, horizon H ∈ {6, 8}.
- Opponent type: a **reactive response table** `R[my_last_action → distribution over opponent actions]`. K = 4-6 types drawn from a known prior.
- Belief state: per-row Dirichlet counts. Because counts are a sufficient statistic, the **exact Bayes-optimal policy** is computable by backward DP (memoise on count vectors, last action, t). Confirm tractability; reduce H or contexts if needed.
- Uses: validate EVPI_θ and R_comp estimators (H1), compare TRIAGE's act/probe choices and regret to the exact optimum (H4), unit-test everything.

### T2 Arena-N (main testbed)
- N independent boss-vs-player duels sharing a per-tick simulation budget. Boss actions `{QuickAttack, HeavyAttack, AreaAttack, Dodge, Block, Reposition}`, player actions `{LightAttack, HeavyAttack, Dodge, Block, Retreat}`.
- State: hp for both (0-10 buckets), distance bucket (3), cooldown/wind-up counters, phase. Decisions are **asynchronous**: an agent needs a decision when its current action ends. This makes demand fluctuate and creates a binding shared budget.
- Add a **hard deadline** per tick: an unserved agent uses a cached plan or greedy action. Report deadline-miss rate.
- Rules table must be designed so that **no action dominates** and the best response depends on the player's action mixture. **Prediction-relevance test (mandatory):** the oracle-model planner must beat the uniform-model planner by a documented margin in every setting, otherwise redesign the rules.
- Player policy library: aggressive, defensive, evasive, mixed-stochastic, random-legal; 2 non-Markov policies (patterns the context cannot capture); 2 reactive-to-boss policies; strategy-shift schedules (style A → B at random times); a library of held-out unseen policies for generalisation.
- Regime sweep for H5: opponent entropy, horizon, context aliasing (misspecification), shift rate, N ∈ {4, 16, 64, 256}, budget level. Target ≥ 100 regimes.
- Human traces: only after supervisor and ethics confirmation, with consent. Not required for the core paper.

### T3 (optional transfer demonstration, high clash risk)
- A small simulated-user "ask a clarifying question vs think longer" task, to show the framework generalises beyond games. Do **not** headline it (see Section 2.2, ask-vs-act work). Only build if T1/T2 are complete and time remains.

### Unity demo (optional, last)
- Render recorded or live TRIAGE decisions in the Unity boss arena. Not used for experiments.

---

## 6. Baselines and oracles

| ID | Method | Purpose |
|---|---|---|
| B0 | Vanilla MCTS, uniform-random opponent | No opponent model |
| B1 | Greedy best response to posterior-predictive opponent, no search | Tests whether search is needed at all |
| B2 | Exact expectimax (depth d) with posterior-mean opponent | Tests whether MCTS is needed in these small action spaces |
| B3 | Fixed-budget MCTS, low / medium / high, posterior-mean model | Standard fixed budget |
| B4 | Sequential Halving at the root (same θ samples) | Strong fixed-budget root allocator |
| B5 | KG / simple-regret-only adaptive (VOI-style, no decomposition) | Isolates the value of the decomposition |
| B6 | Entropy-threshold adaptive budget | Naive uncertainty baseline |
| B7 | Confidence-interval-separation stop (LUCB-style) | Approximates certificate-style stopping |
| B8 | Bayes-adaptive MCTS (BAMCP-style) | Key baseline for PROBE claims |
| B9 | IDS-style information-directed action choice | Optional PROBE baseline |
| O1 | Oracle planner (knows true opponent policy) | Upper bound; total regret reference |
| O2 | Exact Bayes-optimal DP (T1 only) | Ground truth for H1 and H4 |
| O3 | Very-high-budget TRIAGE-free planner under the posterior-predictive | Reference for R_comp (described as an approximate oracle) |

---

## 7. Metrics

**Primary (pre-registered):** normalised decision regret versus O1 (or O2 in T1), plus total simulation count (deterministic cost). The Pareto curve of regret vs simulations is the headline figure.

**Estimator validity (H1):** absolute and relative error of EVPI_θ and R̂_comp vs ground truth; bias vs rollout budget; budget-curve slopes.

**Planning:** regret, agreement rate with the reference action, chosen-action stability across repeated searches, match return, cumulative regret after a shift (and recovery time).

**Compute:** simulations per decision; deadline-miss rate; wall-clock mean/median/p95/p99 as **secondary** (pinned hardware, warm-up excluded); budget utilisation; allocation fairness across agents.

**Routing:** fraction of THINK/PROBE/ACT decisions; probe regret paid vs EVPI reduction achieved; ESS statistics.

**Prediction model (supporting):** multiclass Brier, NLL, classwise ECE (binning reported), prequential online log-loss, performance on held-out and shifted policies.

**Predictive index (H5):** Spearman and Kendall correlation of pilot CRR statistics with realised savings, with bootstrap CIs, on held-out regimes.

---

## 8. Experimental protocol and statistics

1. **Pre-registration.** Before any test run, freeze and timestamp: hypotheses, primary metric, margin δ (suggested: 2% of normalised regret, confirm after a pilot), seed lists, parameter grids, exclusion rules. Store as `prereg/prereg_v1.md` and commit.
2. **Seed discipline.** `SeedSequence.spawn` per (experiment, regime, agent, rollout stream). Dev seeds and test seeds are disjoint. Test seeds are used once.
3. **Splits.** Opponent policies: train/dev/test **by policy and by session**, never by frame. Keep a held-out unseen-policy group.
4. **Repeats.** Choose the number of seeds from pilot variance (target: 95% CI half-width ≤ 10% of the effect of interest; typically ≥ 30 seeds per cell).
5. **Pairing.** Methods are paired by seed and scenario.
6. **Tests.** H2 is a non-inferiority claim: use equivalence/non-inferiority testing (e.g. TOST or a CI that stays within ±δ), not a plain t-test. Other comparisons: paired bootstrap CIs, Wilcoxon signed-rank if assumptions fail. Report effect sizes. Holm correction across the pre-registered family.
7. **Fairness.** Report **equal simulation budget** and **equal wall-clock** comparisons separately.
8. **Reporting.** Number of runs, exclusions, failed runs, every figure regenerable by script. Report negative results.
9. **Sensitivity and ablations:** M ∈ {4, 8, 16, 32, 64}; λ (forgetting); H_eff rule; without split-sample EVPI; without common random numbers; without decomposition (total variance only); without PROBE; without global allocation; context misspecification.

---

## 9. Software architecture

**Stack:** Python 3.11, NumPy, Numba (parallel), SciPy, pandas + pyarrow, matplotlib, pytest, pydantic or dataclasses + YAML configs. A C#/Unity port is optional and last.

```text
triage/
  README.md  pyproject.toml  Makefile  environment.lock
  configs/            # YAML: env, planner, experiment, seeds
  prereg/             # frozen pre-registration
  novelty/            # claim_chart.md, search_log.csv
  src/triage/
    envs/             # t1_repeated_game.py, arena_n.py, rules_tables.py
    models/           # dirichlet_model.py (forgetting, sampling), calibration.py, changepoint.py
    planners/         # rollout_table.py, estimators.py (EVPI, R_comp, KG), triage_policy.py,
                      # allocator.py, baselines/ (greedy, expectimax, fixed_mcts, seq_halving,
                      #   kg_only, entropy, lucb_stop, bamcp, ids)
    oracles/          # exact_bayes_dp.py, oracle_planner.py
    metrics/          # regret.py, compute.py, prediction.py, predictive_index.py
    experiments/      # run_e1_validation.py ... run_e7_sensitivity.py, manifest.py
    logging/          # decision_log schema (parquet), run_metadata.json
  analysis/           # scripts that regenerate EVERY table and figure
  tests/
  unity_demo/         # optional, last
```

**Conventions**
- Environments and planners are pure functions of (state, action, seed). Numba-friendly integer arrays for state and tables.
- Interface (sketch): `Env.step(state, a, b) -> (state, reward, done)`, `OpponentModel.sample_thetas(M, rng)`, `Planner.decide(state, posterior, budget, deadline) -> Decision`.
- **Decision log (one row per decision):** schema_version, experiment_id, regime_id, seed, agent_id, tick, state summary, Q̄ per action, V_mc per action, EVPI_θ, R̂_comp, CRR, KG per action, THINK index, sims used, batches, ESS, route reason (THINK-stopped/PROBE/ACT), chosen and executed action, latency, deadline status.
- **Run metadata JSON:** commit hash, package versions, CPU model, config hash, seeds, wall-clock settings.
- `make reproduce` regenerates all tables and figures from raw logs.

---

## 10. Phased plan with acceptance gates (about 15 weeks)

| Phase | Weeks | Tasks | Gate (must pass before moving on) |
|---|---|---|---|
| P0 Setup and novelty v1 | 1 | Repo, CI, env lock; claim chart v1; first search log; alerts; draft pre-registration | Claim chart has ≥ 5 nearest papers per claim, each read, not guessed |
| P1 T1 and exact oracle | 2-3 | Implement T1; exact Bayes DP; unit tests | DP matches brute-force on tiny cases; deterministic |
| P2 Model and estimators | 3-4 | Dirichlet model with forgetting; sampler; rollout table; EVPI (split-sample), R̂_comp, KG | **H1 tests pass:** estimator error within tolerance; EVPI flat vs budget, R_comp decays. **Milestone A (short-paper / WIP-ready):** decomposition + CRR validated |
| P3 Arena-N and baselines | 5-6 | Arena-N rules; prediction-relevance test; B0-B7 | Oracle beats uniform-model by documented margin; baselines reproducible |
| P4 THINK router | 7 | Decomposition-aware stopping; modes (i) and (ii) | Never exceeds hard limits; beats B5/B6 on dev seeds, or we understand why not |
| P5 Global allocator | 8 | Heap-based allocator; allocation baselines; N sweep | Dev-seed advantage measured; deadline logic correct |
| P6 PROBE | 9 | Probe rule; ESS fallback; BAMCP baseline (B8) | Probe fires mainly when EVPI_θ and H_eff are high; T1 regret vs exact DP measured |
| P7 Shift handling | 10 | Forgetting sweep; optional changepoint; shift schedules | Recovery time measured |
| P8 Freeze | 11 | Freeze code, grids, margin δ, seeds; finalise pre-registration | Commit tag `prereg-freeze`; test seeds untouched |
| P9 Full experiments | 11-13 | E1-E7 on test seeds; ablations; sensitivity | Every result has a run ID and script |
| P10 Analysis | 13 | Pareto curves, non-inferiority tests, phase diagram (H5) | All claims map to evidence; negatives reported |
| P11 Novelty re-check and paper | 14-15 | Re-run search (Section 2.4); red-team review; write paper | Claim chart final; language bounded; venue instructions confirmed |
| P12 Optional | after | Unity demo; T3 transfer | Only if time remains |

**Minimal publishable units (MPU)**
- **MPU-1 (about week 6):** CRR definition, estimator, T1 validation, early Arena-N diagnostic. Suitable for a short or work-in-progress paper if a venue allows.
- **MPU-2 (about week 14):** full TRIAGE evaluation (C3-C6).

---

## 11. Required tests

- Posterior probabilities finite, non-negative, sum to 1; no evidence returns the prior (no crash, no false certainty); updates move in the expected direction; forgetting caps effective sample size.
- Same seed and config give bit-identical logs.
- Exact DP equals brute force on tiny cases; T1 transition and payoff correctness.
- Estimators: EVPI ≥ 0 (up to tolerance); split-sample estimator is less biased than plug-in on T1; R̂_comp → 0 as rollouts grow; EVPI estimate does not trend to 0 as rollouts grow when the posterior is wide.
- Identity check: `EVPI + R_comp` equals total regret vs clairvoyant in synthetic cases with known Q.
- KG index non-negative; zero when one action is certain.
- IS reweighting: weights sum to 1; ESS computed; fallback triggers.
- Allocator never exceeds the tick budget; deadline fallback is logged; no agent starves silently.
- Router returns only legal actions; logs match the executed action.
- Arena rules: health bounds, cooldown constraints, no dominant action, prediction-relevance test.

---

## 12. Risks, kill criteria and pivots

| Risk | Response |
|---|---|
| Greedy (B1) or expectimax (B2) matches MCTS, so search adds nothing | Pivot: report the finding, restrict to regimes where search matters (larger horizon/state), or recast as "when does opponent uncertainty matter?" empirical study |
| EVPI estimator is too noisy or biased | Increase M, use cross-fitting, report bias honestly; fall back to variance-based proxy and say so |
| PROBE adds nothing over BAMCP | Drop C5 from headline claims; keep THINK + allocator + CRR |
| Global allocator no better than equal split | Report as a negative result; characterise when it fails |
| CRR does not predict savings (H5 fails) | Report; the diagnostic remains a descriptive contribution |
| A close paper appears during the project | Update claim chart; narrow claims; the layered design keeps a publishable core |
| Importance reweighting degenerates (low ESS) | Use fresh conjugate samples; report ESS |
| Environment rules make prediction irrelevant | Redesign until the prediction-relevance test passes |
| Time pressure | Use MPU-1 as the fallback; do not fabricate results |
| Human data or IP issues | Scripted agents only until supervisor/ethics confirm; check university IP policy before public release |

---

## 13. Paper plan

**Layered contributions (the paper survives if any single layer overlaps)**
1. Diagnostic and estimator (C1, C2), a measurement tool.
2. Shared-budget allocator (C4).
3. Decomposition-aware stopping (C3).
4. Probe rule (C5).
5. Predictive index and phase diagram (C6).
6. Open-source deterministic benchmark and reproducibility package.

**Paper type:** state it explicitly (algorithmic + empirical). Do not claim more than the experiments support.

**Structure:** Abstract (only measured results) → Introduction → Related work (Section 2.2 table, expanded) → Problem and identity → Method (estimators, THINK, PROBE, allocator) → Testbeds and protocol → Results (validation, savings, allocation, probing/shift, predictive index, ablations) → Discussion and limitations (including simulator realism) → Conclusion → Appendix (search protocol, pre-registration, hyperparameters, full tables).

**Venues:** shortlist after the novelty re-check, and confirm in writing: dates, page limit, review model, publisher, indexing. Candidate families to check (dates not verified here): games-AI venues (CoG, AIIDE), multi-agent/planning venues (AAMAS, ICAPS), computational-science venues, and the ICMICS 2027 organisers for a work-in-progress route. Do not assume any deadline.

**Authorship/IP:** involve a faculty supervisor early (ethics, IP, review). Decide patent vs publish before any public release; algorithms are generally hard to patent in India (check Section 3(k)); take professional advice.

---

## 14. Reference list (everything below must be verified before citing)

Hay, Russell, Tolpin, Shimony (2012) *Selecting Computations: Theory and Applications*, UAI. | Tolpin & Shimony (2012) *MCTS Based on Simple Regret*, AAAI. | Sezener & Dayan (2020) *Static and Dynamic Values of Computation in MCTS*, UAI. | Sezener (2018) thesis, arXiv 1811.03035. | Lin, Kolobov, Kamar, Horvitz (2015) *Metareasoning for Planning Under Uncertainty*, arXiv 1505.00399. | Frazier, Powell, Dayanik (2008) knowledge-gradient policy. | Karnin, Koren, Somekh (2013) Sequential Halving, ICML. | Guez, Silver, Dayan (2012) BAMCP, NeurIPS. | Russo & Van Roy (2014) information-directed sampling. | Adams & MacKay (2007) Bayesian online changepoint detection. | Uriarte & Ontañón (2016), AIIDE. | Kim & Kim (2017), IEEE CIG. | Goodman & Lucas (2020), arXiv 2006.08659. | Kohankhaki et al. (2024), AAAI. | arXiv 2610.15461, 2310.01791, 2606.26463, 2607.13007, 2406.02103, 2601.06407, 2609.37588, 2608.16033, 2512.11213, 2606.12646. | Bickford Smith et al. (2025), ICML (uncertainty decomposition). | "Planning with Quantized Opponent Models" (Yu, Su, Lu), venue UNVERIFIED.

---

## 15. Status snapshot (27 November 2026)

- [ ] Repository created
- [ ] Novelty claim chart v1 and search log
- [ ] Pre-registration drafted
- [ ] T1 and exact Bayes DP
- [ ] Estimators validated (H1)
- [ ] Arena-N and baselines
- [ ] THINK router, allocator, PROBE
- [ ] Experiments and analysis
- [ ] Paper

**Nothing above is done. Do not tell anyone the system exists.**

---

## 16. First message to paste into ChatGPT (together with this file)

> Read the attached TRIAGE master plan fully. Do not write code yet. First reply with: (1) a short summary in your own words of the core identity (EVPI_θ + R_comp) and why compute cannot reduce EVPI_θ; (2) any mistakes, ambiguities or infeasible parts you find in the plan, especially in Sections 4.3-4.4, T1 tractability, and the requirement that opponent feedback depends on the agent's own action; (3) a concrete Phase P0 and P1 task list with file names. Then wait for my approval before implementing. Never invent results or citations, and label anything you are unsure about as UNVERIFIED.

**Final operating rule:** One version of the truth. Every claim traces to code, a config, a seed list and a run ID. Build the smallest reproducible system that tests the question, then expand.


---

# Appendix B — Complete Track A v3 manuscript (source reproduction)

The following is the complete Track A v3 manuscript text preserved in the read-only archive, including its registered results, exploratory analyses, discussion, limitations, declarations, references, and appendices.

# When Does More Computation Not Help? Separating Information and Computation Regret in Shared-Budget Decisions: A Preregistered Stress Test

**Authors:** [Author names and affiliations — to be filled in]
**Draft:** v3, 30 November 2026 | **Status:** internal revision; not yet submitted
**Companion files:** `analysis/trackA_exploratory_analysis.py`, `results/trackA_results.json`, `results/table1_budget_buys.csv`, `results/table2_h5_components.csv`, `results/table3_evpi_scaling.csv`, and `figures/fig1_budget_buys.png`–`fig3_evpi_scaling.png`

> **Track A scope and integrity note.** This revision is an honest empirical paper based on the existing confirmatory record plus separately labelled post-hoc analyses. The original P9 results, seed-use ledger, preregistration, source tree and hashes were not modified. No P9 test seed was replayed or consumed. The B1 diagnostic is a fresh synthetic-state exploratory analysis, not a reconstruction of E2, E3 or E5.

> **Reading guide.** Sections 1–5 report a preregistered confirmatory study. Section 6 reports **post-hoc, exploratory** analyses written after the confirmatory results were known; every result there is labelled exploratory. No claim in this paper asserts that the studied method outperforms established methods. Items in square brackets are placeholders to be completed by the authors.

---

## Abstract

Planning agents can be uncertain about a decision for two different reasons: they may have simulated too little (computation can help), or they may know too little about the opponent (only new observations can help). We study an operational decomposition of expected decision regret into an information term (EVPI of the opponent model) and a finite-computation term (R_comp), and a family of controllers built on it: a decomposition-aware THINK router, a shared-budget global allocator across agents, and a PROBE rule. We preregistered five hypotheses (H1–H5), froze code, configuration, runtime and test seeds, and ran the confirmatory study on a repeated Bayesian game (T1) and an asynchronous multi-agent boss-fight abstraction (Arena-N). **All five preregistered gates failed.** At equal simulation budget, equal split had lower regret than the global allocator at N = 16, 64 and 256 (paired differences 0.034, 0.031, 0.023 normalized regret); the held-out Spearman correlation between pilot CRR and compute savings was −0.25 against a required +0.60. A bounded positive result held: exponential forgetting (λ = 0.90) lowered cumulative regret relative to no forgetting in all four synthetic shift regimes. Separately labelled exploratory analyses identify a one-step testbed mismatch: the rollout-greedy procedure estimates a posterior-mean value that can be computed directly. In a new synthetic-state diagnostic, 48 rollout simulations agreed with exact posterior-mean greedy selection in 51.9% of cases; exact evaluation used zero Monte Carlo rollouts but still incurred arithmetic runtime. The original E2/E3/E5 outputs do not preserve decision-level posterior states, so the fraction of their reported gaps that would vanish under B1 is not reconstructible. The preregistered H5 sign also conflicts with the framework's directional intuition, and a separate Arena-N EVPI estimator check follows approximately the expected inverse-square-root error rate. We distil these into an evaluation checklist for compute-allocation claims. We make no novelty or superiority claim.

---

## 1. Introduction

Metareasoning asks when an agent should stop thinking and act [1, 3, 4, 5, 6]. A planning agent facing an opponent whose behaviour it must learn has two distinct reasons to hesitate. If its estimate of which action is best is noisy because it has run few simulations, more computation helps. If the ambiguity comes from not knowing the opponent, additional simulation under the same belief cannot remove it; only observation can, possibly after a deliberate probing action.

This paper tests a framework built on that distinction. We define, for a decision, the expected value of perfect information about the opponent model (EVPI) and the expected regret caused by finite computation (R_comp), and show that total regret relative to a clairvoyant equals their sum (Section 3). A ratio of the two, the Compute Reducibility Ratio (CRR), was proposed as a diagnostic and as an input to allocation. On top of the decomposition we built (i) a THINK router that stops computing when a knowledge-gradient index falls below a cost, (ii) a global allocator that distributes a shared simulation budget across many agents, and (iii) a PROBE rule that takes an informative action when the expected reduction in EVPI, weighted by how often the learned information will be reused, exceeds its immediate cost.

We evaluated the framework under a preregistered protocol with frozen code and seeds. **The result is negative.** All five confirmatory hypotheses failed (Section 5). Because the protocol and its deviations are fully documented, the negative result is informative, and we use post-hoc analyses (Section 6, clearly separated) to explain why it occurred.

**Contributions** (each bounded by the evidence reported here):

1. **A fully disclosed preregistered negative result** for a decomposition-guided THINK/PROBE/ACT framework and a shared-budget allocator in two synthetic testbeds, including the seed-use history and protocol amendments.
2. **A post-hoc diagnosis, labelled exploratory,** of three plausible mechanisms: (a) in the one-step testbed the simulated quantity is available exactly from posterior means without Monte Carlo rollouts, so rollouts add estimation noise; (b) the preregistered H5 sign was inconsistent with the framework's logic and the ratio CRR is degenerate and scale-free, while R_comp alone is a stronger correlate of savings; (c) the EVPI estimator error follows the Monte Carlo rate, so tolerance and sample count must be matched.
3. **An evaluation checklist** for claims about computation allocation (Section 7.3).
4. **A bounded positive result:** exponential forgetting reduced cumulative regret under four synthetic shift regimes. This is a textbook mechanism and is reported as supporting evidence only.

We do **not** claim that the decomposition identity is new (it is an add-and-subtract identity from decision theory), that the framework is novel, or that any controller outperforms a published baseline.

---

## 2. Related work

The closest work falls into six overlapping strands. The distinctions below are based on the cited papers' problem formulations and reported evaluations; they are not claims that the present study is novel.

- **Rational metareasoning and learned computation selection.** Russell and Wefald [1] treat computation itself as an action whose value is its expected effect on the eventual decision. Halpern and Pass [2] formalize costly computation by allowing the decision-maker to choose among algorithms/Turing machines while accounting for computational complexity in utility; their focus includes computational information and belief/decision effects, rather than a shared simulation scheduler for a population of agents. Callaway et al. [3] introduce Bayesian metalevel policy search (BMPS), learning a computation-selection policy from VOI/VPI features and evaluating stopping, allocation among competing options, and planning. BMPS is a particularly important missing comparator for the present study: our preregistered experiments did not compare against it, so the current results cannot establish an advantage over learned rational-metareasoning policies.

- **Value of computation in planning and MCTS.** Hay et al. [4] develop a general theory and applications for selecting computations; Tolpin and Shimony [5] study MCTS policies based on simple regret. Sezener's 2018 master's thesis [20] defines static and dynamic VOC for MDP planning, studies their temporal and asymptotic properties, and develops VOC-guided MCTS; Sezener and Dayan [6] subsequently present static and dynamic VOC for MCTS, explicitly accounting for future computations and their effects on later actions. Lin et al. [7] address metareasoning for planning under uncertainty. These works make it essential to distinguish the present paper's diagnostic split between posterior/model uncertainty and finite-computation action-selection regret from established VOC objectives. In particular, the current one-step Arena-N path estimates a posterior-mean quantity that is analytically available; it should not be conflated with the multi-step VOC/MCTS settings in [6] and [20].

- **Recent computation-allocation formulations.** Tuisov [13] gives a general terminally evaluated computation-allocation model with a metalevel Bellman formulation, and relates simple-regret VOC to knowledge-gradient quantities. Its scope is explicitly terminal: intermediate computations affect utility through the final decision. This differs from the repeated interactive Arena-N setting, where external rewards accrue during play, but the shared internal-computation allocation question is directly relevant. Tuisov also stresses that myopic VOC can miss computations whose value appears only through later descendants, a caution for one-step KG heuristics. Muppidi et al. [17] study real-time RL where the environment advances during deliberation and learn a state-dependent planning-budget gate; this adds wall-clock/environmental delay as a first-class cost, unlike the simulation-count-centric equal-budget comparison here. Massas and Indelman [18] develop robust MCTS with deterministic anytime value bounds and root-action certification under transition uncertainty. Their guarantee-driven robust-planning objective is not the same as posterior expected regret decomposition, but it is a relevant alternative for early stopping and computational efficiency.

- **Prospective portfolio-level metacontrol.** Al Nazi and Dipta [14] introduce TRIAGE for LLM task portfolios: a model commits in advance to task selection, ordering and per-task token allocations, scored against random and oracle references. This shares the prospective shared-budget framing at a high level, but differs in domain (LLM task solvability/cost), resource (tokens), and absence of interactive game-state transitions. It also creates a public title/name collision for “TRIAGE”; the manuscript therefore uses a descriptive title and does not imply methodological equivalence.

- **Opponent modelling coupled to search.** Goodman and Lucas [15] compare MCTS and rolling-horizon evolutionary algorithms under opponent models of varying accuracy in a simplified RTS game. Their results show that planner sensitivity to model error differs by search method, and that modelling opponent actions within MCTS can be more robust than relying on an explicit inaccurate opponent model. Uriarte and Ontañón [16] use probabilistic models learned from StarCraft replay data to improve MCTS policies. These papers motivate testing opponent-model uncertainty jointly with planning, but neither is a direct test of shared compute allocation or the EVPI/R_comp diagnostic used here.

- **Information value and uncertainty.** Knowledge-gradient policies [8], information-directed sampling [9], and Bayes-adaptive MCTS [10] address information acquisition or planning under uncertain models. Carlin and Zilberstein [11] and Langlois et al. [12] study decentralized/multiagent metareasoning. Work on aleatoric and epistemic uncertainty [21] is relevant to the distinction between outcome noise and reducible model uncertainty, but it does not by itself establish the decision-regret identity used here. Frazier and Powell [22] show that marginal information value can be non-concave, warning against assuming myopic information-allocation indices behave monotonically.

The present study is narrower than these general frameworks: it reports a preregistered negative evaluation of one implemented controller family on two synthetic testbeds, plus post-hoc diagnostics. It did not include BMPS, dynamic VOC, canonical IDS, or an independent BAMCP implementation as full matched baselines. Consequently, the paper makes no superiority, novelty, or comprehensive-baseline claim.

---

## 3. Framework

### 3.1 Setting
A decision-maker (the boss) repeatedly chooses an action a from a finite set A. The opponent's behaviour is governed by an unknown model θ. The decision-maker holds a posterior over θ (Dirichlet per context, with optional exponential forgetting factor λ ∈ (0, 1]) and has a value function Q_θ(a), the expected return of action a under θ.

### 3.2 Regret decomposition
Condition on the observed data D and its posterior p(θ | D). Let
- Q̄_a(D) = E[Q_θ(a) | D], the posterior-predictive value;
- a_B(D) ∈ argmax_a Q̄_a(D), a Bayes-optimal action (with a fixed tie-breaking rule);
- EVPI(D) = E[max_a Q_θ(a) | D] − max_a Q̄_a(D) ≥ 0;
- ξ denote the computation algorithm's internal randomness, and A_c(D, ξ) its selected action;
- R_comp(D) = E_ξ[max_a Q̄_a(D) − Q̄_{A_c(D,ξ)}(D) | D] ≥ 0.

**Proposition 1 (conditional diagnostic identity).** If, conditional on D, the computation randomness ξ is independent of θ, then the expected regret relative to an oracle that knows θ, averaged over both θ and ξ, satisfies

E_{θ,ξ}[max_a Q_θ(a) − Q_θ(A_c(D,ξ)) | D] = EVPI(D) + R_comp(D).

*Proof.* Conditional independence gives E_{θ,ξ}[Q_θ(A_c) | D] = E_ξ[Q̄_{A_c}(D) | D]. Add and subtract max_a Q̄_a(D):

E_θ[max_a Q_θ(a) | D] − E_ξ[Q̄_{A_c}(D) | D]
= [E_θ max_a Q_θ(a) | D − max_a Q̄_a(D)] + [max_a Q̄_a(D) − E_ξ Q̄_{A_c}(D) | D]. ∎

This is an add-and-subtract identity under an explicit conditional-independence assumption, not a new theorem about arbitrary planners. If the action-selection computation samples θ and uses that same draw to select A_c (as in some posterior-sampling/Bayesian-adaptive planners), ξ and θ are not conditionally independent in this representation; the identity must not be applied without redefining the joint expectation or deriving the appropriate decomposition. EVPI(D) is posterior/model uncertainty for the specified value functions; additional computation under an unchanged posterior does not itself create new environmental information. R_comp(D) measures the expected Bayes-action loss induced by the computation policy and can be reduced by better computation, subject to the cost of obtaining it.

### 3.3 Compute Reducibility Ratio
CRR = R_comp / (R_comp + EVPI_θ), defined when the denominator is positive. It lies in [0, 1], equals 1 when EVPI_θ = 0 and R_comp > 0, and equals 0 when R_comp = 0 and EVPI_θ > 0. It is undefined at 0/0 (the repository returns an explicit status). Two properties matter for later results: CRR is **scale-free** (a decision with tiny regrets can have the same CRR as one with large regrets), and it is **degenerate at the boundaries** whenever either estimate is exactly zero.

### 3.4 Estimators and controllers (as implemented)
- **EVPI.** In the one-step Arena-N setting, Q̄ is computed exactly from the posterior-mean response matrix, and the first term of EVPI is estimated from M posterior draws. In T1 (experiment E1), a one-step fixed-continuation estimator is used with M ∈ {4, 8, 16, 32, 64} and rollouts per model ∈ {8, 32, 128}.
- **R_comp.** Estimated by simulating the rollout-greedy choice and measuring its regret against the Bayes action.
- **THINK router.** Runs batches of simulations while a Monte-Carlo knowledge-gradient (KG) index divided by batch cost exceeds a threshold; its decision rule is discounted by CRR.
- **Global allocator.** A heap over agents; the priority of agent *i* is its KG index multiplied by its current CRR (`allocator.py`, function `_index`); the total simulation budget per epoch is fixed and identical across compared methods.
- **PROBE.** Takes an informative action when H_eff × (expected EVPI reduction) exceeds the immediate cost, where H_eff is a context-reuse proxy.
- **Baselines.** B0 uniform-opponent MCTS, B1 greedy best response to the posterior, B2 exact expectimax, B3 fixed-budget root MCTS (depth 4), B4 sequential halving, B5 KG-only, B6 entropy threshold, B7 LUCB-style stopping, B8 a Bayes-adaptive-MCTS-style planner (approximate, calibrated against exact T1 dynamic programming), and a one-step IDS comparator. Allocation baselines: equal split, entropy-proportional, round robin, per-agent adaptive with an equal share.

---

## 4. Testbeds and protocol

### 4.1 T1: repeated Bayesian game with an exact oracle
A small repeated game with a Dirichlet opponent model (prior concentrations 1.1, 1.0, 1.0 in E1) for which exact Bayes-optimal play is computable by dynamic programming. E4 uses horizon 6.

### 4.2 Arena-N: asynchronous boss-versus-player abstraction
N independent boss–player duels share a per-epoch simulation budget with a hard deadline; an agent that is not served uses a cached plan or a greedy action. Boss actions: QuickAttack, HeavyAttack, AreaAttack, Dodge, Block, Reposition. Player actions: LightAttack, HeavyAttack, Dodge, Block, Retreat. The boss-perspective one-step payoff matrix used by THINK, the allocator and several baselines is:

| Boss action \ Player action | Light | Heavy | Dodge | Block | Retreat |
|---|---|---|---|---|---|
| QuickAttack | 2.0 | 1.0 | −1.5 | −1.0 | −2.0 |
| HeavyAttack | 4.0 | 3.0 | −3.0 | 0.0 | −2.0 |
| AreaAttack | 1.0 | 2.0 | 1.5 | −2.0 | 0.0 |
| Dodge | −1.0 | −2.0 | 3.0 | 1.0 | 2.0 |
| Block | −2.0 | −1.0 | 0.0 | 3.0 | 1.0 |
| Reposition | 0.0 | −1.0 | 1.0 | 0.0 | 3.0 |

Payoff range = 7.0 (maximum 4.0, minimum −3.0). The opponent library includes scripted, stochastic, non-Markov, reactive and shifting policies; held-out test-only policies (`test_switchback`, `test_state_aware`) were absent from all development phases.

### 4.3 Preregistration and freeze
A master plan (SHA-256 `c87ccd47477780c52edd32743353b5bfef6605b5ff6a04ac49ef70dbf0a3e9e6`) and an operational supplement fixed hypotheses H1–H5, thresholds, experiments E1–E7, statistical procedures and test-seed streams before any confirmatory run. Code, configuration and runtime hashes were bound to the git tag `prereg-freeze` (commit `e91c005f45640c2be91329a0c28a463a98d2396f`). A first candidate seed family was retired after reduced smoke tests touched its roots; the final family was never used in a dry run.

### 4.4 Preregistered hypotheses

| ID | Hypothesis | Frozen gate |
|---|---|---|
| H1 | EVPI estimator accuracy (T1, E1) | RMSE ≤ 0.01 normalized, vs. a 2,000,000-draw numerical reference, at every M |
| H2 | THINK non-inferiority (E2) | One-sided 95% upper bound of (THINK − 512-simulation reference) normalized regret ≤ δ = 0.02 |
| H3 | Global allocator beats equal split and the gap grows with N (E3) | Paired comparisons at N = 4, 16, 64, 256 and a bootstrap slope over log₂ N |
| H4 | PROBE improves over ACT and stays within ε = 0.02 of exact DP (E4) | Paired bootstrap on T1; Arena-N reward intervals |
| H5 | CRR predicts savings (E5) | Held-out Spearman ρ ≥ +0.60 between pilot CRR and quality-qualified compute savings |

### 4.5 Seeds, sizes and deviations
- E2: 30 paired episodes × 2 held-out policies (60 pairs), 6 decisions per episode, budget 48 simulations, reference 512, batch size 2.
- E3: 30, 30, 117 and 40 paired seeds at N = 4, 16, 64, 256; 30 epochs per run; a separate equal allocator-call-time study (0.5 s per method-seed, 30 seeds per N).
- E5: 120 held-out regimes, 30 evaluation replicates each.
- E6: four shift regimes, 40 paired seeds, 150 decisions.
- E7: M ∈ {4, 8, 16, 32, 64}, 60 replicates per M.
- **E3 amendments.** The first E3 attempt was interrupted at a 300-second command limit before producing output; its seed streams were permanently retired. Amendment 1 was abandoned before output after a sample-size correction; its streams were also retired. Amendment 2 used fresh seeds and restored the sample counts above, which come from the earlier development-phase precision design. All attempts are recorded in a seed-use ledger. This history means E3 is not a pristine one-shot run, and the sample sizes were chosen after observing runtime difficulty, not outcomes.
- **Software verification.** The repository's 207 tests passed in the original environment (CPython 3.13.5) and in an independent re-run in a different environment (CPython 3.12.3). The confirmatory experiments were not independently re-executed.

---

## 5. Preregistered results (confirmatory)

### 5.1 Summary

| Hypothesis | Outcome | Key evidence |
|---|---|---|
| H1 | **Fail** | EVPI RMSE (normalized) 0.0874, 0.0627, 0.0354, 0.0251, 0.0178 for M = 4, 8, 16, 32, 64; tolerance 0.01 missed at every M |
| H2 | **Fail** | Mean THINK − reference = 0.0324 (95% CI [0.0103, 0.0553]); one-sided upper bound 0.0517 > 0.02 |
| H3 | **Fail** | Equal split had lower regret at N = 16, 64, 256; N = 4 inconclusive; slope CI includes 0 |
| H4 | **Fail** | PROBE not distinguishable from ACT, IDS or exact DP; intervals far wider than ε |
| H5 | **Fail** | Held-out Spearman ρ = −0.250 (95% CI [−0.439, −0.046]) vs. required +0.60 |

### 5.2 H1: estimator accuracy
The EVPI RMSE depended only on M (it was identical across rollouts-per-model and across the two sampling arms, because EVPI error arises from posterior draws). Mean normalized EVPI error (bias) was −0.0250, +0.0139, −0.0034, −0.0040 and −0.0028 at M = 4, 8, 16, 32, 64. The numerical reference used 2,000,000 draws (standard error 0.000206, raw units). Mean normalized R_comp was between 0.008 and 0.017 in every cell. The RMSE decreased with M but remained above 0.01 at M = 64; Section 6.3 examines this scaling.

### 5.3 H2: THINK non-inferiority (E2)
THINK used 11.76 simulations per decision against 48 for B4–B7 and 512 for the reference. Normalized regret: THINK 0.1689; B3 reference 0.1365; B4 0.1370; B5 0.1691; B6 0.1565; B7 0.1692. Mean cumulative reward: THINK −0.333; B3 0.633; B4 0.183; B5 0.075; B6 −0.700; B7 −0.842. The paired THINK-minus-reference difference was 0.0324 (95% CI [0.0103, 0.0553]), so non-inferiority at δ = 0.02 was not established.

*Interpretive caveat.* The E2 regret endpoint is a one-step normalized regret; THINK, B4, B5, B6 and B7 draw one-step payoffs, whereas the B3 reference is a depth-4 root MCTS. The greedy exact baseline B1 was not part of the confirmatory E2 comparison (see Section 6.1).

### 5.4 H3: shared allocator (E3)
Global-minus-equal-split paired differences in normalized regret (positive favours equal split):

| N | Paired runs | Mean difference | 95% CI | Holm-adjusted p | Global lower in |
|---|---|---|---|---|---|
| 4 | 30 | +0.0378 | [−0.0032, 0.0784] | 0.264 | 33.3% of runs |
| 16 | 30 | +0.0338 | [0.0144, 0.0537] | 0.0052 | 26.7% |
| 64 | 117 | +0.0306 | [0.0252, 0.0360] | 2.4 × 10⁻¹⁵ | 12.0% |
| 256 | 40 | +0.0226 | [0.0183, 0.0267] | 1.2 × 10⁻¹⁰ | 5.0% |

The bootstrap slope of the global-minus-equal difference over log₂ N was −0.000349 (95% CI [−0.001238, 0.000541]); the advantage-growth hypothesis was unsupported. Mean normalized regret was about 0.65–0.69 for every allocator; global allocation had 0.6928, 0.6852, 0.6819 and 0.6789 at N = 4, 16, 64, 256 against 0.6550, 0.6514, 0.6513 and 0.6563 for equal split. The four non-global allocators differed from one another by at most about 0.03 at N = 4 and by about 0.01 or less at N ≥ 16.

Simulation fairness (Jain index) was 0.852, 0.766, 0.743, 0.739 for global allocation versus 0.988, 0.977, 0.977, 0.977 for equal split. Mean allocator-call latency at N = 4, 16, 64, 256 was 0.0070, 0.0289, 0.1135, 0.4538 s for global allocation versus 0.00063, 0.0024, 0.0090, 0.0354 s for equal split.

In the separate equal allocator-call-time study, global allocation completed about 402–424 decisions per second against 5,025–5,351 for equal split, and its normalized regret (0.582, 0.738, 0.926, 1.305 at N = 4, 16, 64, 256) exceeded equal split's (0.493, 0.539, 0.617, 0.735). This study measures allocator-call time only and excludes environment stepping and logging.

### 5.5 H4: PROBE (E4)
On T1 (64 paired episodes, horizon 6) the paired PROBE-minus-ACT regret was +0.0156 (95% CI [−0.250, 0.273]); PROBE minus the one-step IDS comparator was +0.0391 ([−0.203, 0.281]); regret against exact DP had point estimate −0.0156 ([−0.250, 0.227]). With ε = 0.02, these intervals are far too wide to support either improvement or proximity, and the sign of a point estimate carries no interpretation. On Arena-N the reward-per-event interval was [−0.0388, 0.1190] and reward per served decision [−0.0688, 0.1427]. The B8-style planner agreed with the exact action in 54.7%, 62.7% and 68.0% of calibration runs at 256, 512 and 2048 simulations, with mean exact-action regret 0.0390, 0.0387 and 0.0159; it is an approximate baseline, not an independently validated second BAMCP implementation.

### 5.6 H5: CRR as a predictive index (E5)
On the 120 held-out regimes, Spearman ρ between pilot CRR and quality-qualified savings was −0.2496 (95% CI [−0.439, −0.046]); the preregistered gate required +0.60. The descriptive development correlation was +0.151 and was not used in the decision. Mean quality-qualified savings were 0.554 and 92.5% of regimes were non-inferior under the per-regime rule; raw (unqualified) compute savings had ρ = −0.073 with CRR.

### 5.7 E6: shift handling (supporting, bounded)
Exponential forgetting with λ = 0.90 lowered mean cumulative normalized regret relative to no forgetting in all four synthetic shift regimes (n = 40 paired seeds each; Holm-adjusted Wilcoxon p ≤ 1.0 × 10⁻⁴):

| Regime | No forgetting | λ = 0.90 | Paired mean difference |
|---|---|---|---|
| Abrupt, full model | 34.60 | 18.26 | −16.33 |
| Abrupt, single context | 21.64 | 15.89 | −5.75 |
| Gradual, full model | 29.84 | 15.45 | −14.39 |
| Scheduled, full model | 33.02 | 20.80 | −12.22 |

The fraction of runs with an observed recovery was higher with λ = 0.90 (0.95, 0.975, 0.925, 0.5875) than without forgetting (0.40, 0.825, 0.375, 0.3625). The row-wise BOCPD detector recorded **zero** alarm detections at its registered threshold (0.25) in all four regimes, yet its regret differed from no forgetting (19.44, 14.91, 17.34, 19.98 against 34.60, 21.64, 29.84, 33.02); we did not investigate this and do not interpret it. The oracle-known-shift reset is a privileged diagnostic and not an upper bound (in the gradual regime its regret, 23.25, exceeded that of λ = 0.90, 15.45).

### 5.8 E7: posterior-sample sensitivity
Normalized regret for M = 4, 8, 16, 32, 64 was 0.0807, 0.0855, 0.0814, 0.0855, 0.0895 (60 replicates each), with mean simulations of 9.1–9.3 per decision: no monotone benefit from larger M in this setting.

---

## 6. Exploratory analyses (post-hoc)

> **These analyses were designed and run after the confirmatory results were known.** They use no P9 test seeds, are not preregistered, and should be read as hypothesis-generating explanations. The independent synthetic RNG seeds, H5 source file, analysis code and outputs are in the companion files. Every Section 6 table and figure is exploratory/post-hoc.

### 6.1 What does the simulation budget buy? (one-step Arena-N; R1/R2 diagnostic)

**Exploratory / post-hoc.** In the THINK router, allocator and one-step baselines B4–B7, a rollout draws an opponent response from the posterior-mean response row and reads the one-step payoff. The expected value of that draw is exactly computable as \(q_a = \sum_j p_{aj} u_{aj}\), which is also the posterior-predictive action value used by the exact greedy B1 baseline. In this setting, the rollout-greedy procedure adds Monte Carlo selection noise around a known expectation. B0 and B3 use multi-step MCTS and are not covered by this one-step equivalence.

We generated 300 independent synthetic Dirichlet posterior states (0–40 observations per context) and compared equal-per-action rollout budgets with exact posterior-mean greedy selection. The intervals below are 95% bootstrap intervals over posterior states; they do not represent uncertainty over P9 episodes or policies.

| Total rollout simulations | Normalized \(R_{comp}\) [95% CI] | Agreement with exact action [95% CI] |
|---:|---:|---:|
| 12 | 0.0637 [0.0614, 0.0661] | 35.8% [34.2%, 37.4%] |
| 24 | 0.0475 [0.0458, 0.0492] | 43.5% [41.8%, 45.3%] |
| 48 | 0.0331 [0.0320, 0.0342] | 51.9% [50.0%, 54.0%] |
| 96 | 0.0207 [0.0198, 0.0216] | 61.7% [59.6%, 63.9%] |
| 192 | 0.0120 [0.0114, 0.0127] | 70.7% [68.5%, 72.9%] |
| 384 | 0.0063 [0.0058, 0.0068] | 78.6% [76.4%, 80.7%] |
| 768 | 0.0033 [0.0029, 0.0036] | 84.5% [82.5%, 86.5%] |
| 1536 | 0.0016 [0.0014, 0.0019] | 88.9% [87.0%, 90.6%] |
| **Exact B1 (0 rollout simulations)** | **0** | **100%** |

Mean normalized EVPI across these synthetic states was 0.0226. Under the decomposition, the exact greedy action therefore has total regret 0.0226 relative to the clairvoyant benchmark, while the 48-rollout procedure has estimated total regret 0.0557 (0.0226 + 0.0331). Exact greedy means zero Monte Carlo rollouts, **not zero CPU cost**: computing the posterior mean and action values still takes time. No equal-wall-clock comparison was performed.

**R1 limitation: original P9 comparisons cannot be reconstructed.** The archived E2 records preserve episode-level summaries; E3 preserves allocator-run aggregates; E5 preserves regime and episode summaries. None stores the per-decision posterior parameters or exact-Q vectors required to replay each decision against B1. Therefore, the proportion of the original E2/E3/E5 gaps that would vanish under B1 is **not estimable from the preserved outputs**. We did not replay P9 seeds, reconstruct missing states, or alter the confirmatory records. This subsection is a separate synthetic-state diagnostic only; it must not be described as an E2/E3/E5 re-analysis.

A cross-check on 20 synthetic states gave mean raw \(R_{comp}\) 0.1283 for the standalone calculation and 0.1292 for the repository estimator at 16 rollouts per action; maximum absolute difference was 0.0229, consistent with the independent Monte Carlo streams used for the two estimates. See `figures/fig1_budget_buys.png` and `results/table1_budget_buys.csv`.

*Implication.* This is evidence about the one-step known-model setting, not evidence that exact greedy dominates multi-step search in general. Before claiming a computation-allocation method is useful, the testbed must pass a necessity gate showing that exact evaluation is unavailable or that a simulation planner beats exact greedy/expectimax by a pre-specified margin.

### 6.2 Why H5 failed: sign, components and degeneracy of CRR
**Exploratory / post-hoc.** The framework’s qualitative intuition suggests that when CRR is low (a larger information-driven share), computation may be less useful and savings may be higher, corresponding to a negative CRR–savings association. The preregistered gate nevertheless demanded ρ ≥ +0.60. The original confirmatory H5 remains **failed**; the following directional and component analyses are post-hoc and do not repair that failure. We report both the registered direction and its theory-consistent reverse, alongside two-sided component and partial-rank associations, rather than retroactively choosing a new confirmatory sign.

| Statistic (120 held-out regimes; bootstrap over regimes) | Estimate | 95% CI |
|---|---|---|
| Spearman ρ(CRR, savings) | −0.250 | [−0.438, −0.054] |
| Spearman ρ(1 − CRR, savings) | +0.250 | [0.054, 0.438] |
| Kendall τ(1 − CRR, savings) | +0.173 | — |
| Spearman ρ(R_comp, savings) | −0.511 | [−0.638, −0.358] |
| Spearman ρ(EVPI, savings) | −0.432 | [−0.580, −0.265] |
| Spearman ρ(EVPI, R_comp) | +0.639 | — |
| Partial rank correlation of R_comp given EVPI | −0.338 | [−0.505, −0.165] |
| Partial rank correlation of EVPI given R_comp | −0.160 | [−0.352, 0.051] |

(The confirmatory interval in Section 5.6 is retained unchanged. This post-hoc interval uses a separate vectorized 4,000-resample bootstrap; neither interval changes the registered H5 verdict.)

Three observations follow. (i) The compute-reducible part behaves as the framework predicts: regimes with more R_comp admit less quality-preserving saving, even after controlling for EVPI. (ii) The information part does not show the predicted positive effect: its partial correlation is negative, with an interval that includes zero. (iii) CRR is a weaker signal than R_comp itself and is degenerate: 12.5% of regimes have CRR exactly 0 and 3.3% exactly 1. The shift indicator is also related to savings (mean qualified savings 0.4996 for shifted regimes versus 0.6085 for unshifted; Spearman −0.295), so regime properties other than CRR account for part of the variation. See `fig2_h5_predictors.png`. The post-hoc results do not establish a causal allocation rule. They motivate a future design that keeps \(R_{comp}\) and EVPI as separate predictors, preregisters the sign or uses a two-sided/partial-correlation estimand, and states how zero denominators are handled. CRR at 0/0 remains undefined and must be represented as an explicit status, not silently coerced to a numeric endpoint.

### 6.3 EVPI estimator scaling in Arena-N (R6 short validation)

**Exploratory / post-hoc.** The confirmatory E1/T1 RMSE values in Section 5.2 are retained as registered. The separate Arena-N check below uses 20 fresh synthetic posterior states and 80 Monte Carlo replicates per sample size. Its reference is a randomized Sobol quadrature over independent Gamma transforms of the six Dirichlet rows (four independent scrambles, \(2^{14}\) points per scramble, 65,536 points per posterior). The maximum estimated standard error of the reference was 0.00051 raw payoff units (median 0.00021), below the Monte Carlo estimator RMSE throughout the grid. This is a high-precision numerical reference, not a symbolic closed-form oracle.

| Posterior samples \(M\) | 4 | 8 | 16 | 32 | 64 | 128 | 256 | 512 | 1024 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| RMSE / Arena payoff range | 0.0223 | 0.0157 | 0.0117 | 0.0080 | 0.0056 | 0.0040 | 0.0029 | 0.0021 | 0.0014 |

The fitted log–log slope was −0.495, close to the inverse-square-root reference rate. In this Arena-N setting the 0.01 normalized tolerance was first met at \(M=32\). This does not retroactively pass H1: E1 uses the distinct T1 setting, payoff scale and registered numerical reference. Do not combine the two curves or transfer the Arena-N sample-size conclusion to T1. See `figures/fig3_evpi_scaling.png` and `results/table3_evpi_scaling.csv`.

### 6.4 Why the global allocator underperformed (descriptive)
The allocator priority multiplies the KG index by the current CRR (Section 3.4). Given the boundary behaviour of CRR (Section 6.2), agents whose CRR is zero receive priority zero, consistent with the observed low Jain fairness (0.74–0.85 versus about 0.98 for equal split), although we did not run a controlled ablation. Allocator overhead was large (up to 0.45 s per call at N = 256). The marginal value of information need not be concave, which can complicate myopic allocation rules [22]. A controlled test of these explanations requires a new preregistered study.

---

## 7. Discussion

### 7.1 Summary
The confirmatory evidence does not support H1–H5. The exploratory analyses suggest that the null results are largely explained by the testbed and hypothesis design rather than by evidence that the identity is wrong: in the one-step testbed computation has little to buy, the H5 sign was inconsistent, and the EVPI tolerance outran the tested sample count. The one result with a clear confirmatory benefit, exponential forgetting under shift, is a standard mechanism.

### 7.2 What the evidence does and does not show
- It does **not** show that decomposition-guided compute allocation fails in general; the testbed is synthetic and one-step, and exact posterior-mean evaluation avoids rollouts but still has CPU cost.
- It does **not** show that the identity or CRR is wrong; it shows that CRR (as a ratio) predicted savings poorly in 120 synthetic regimes, and that R_comp correlated more strongly.
- It **does** show that, in this testbed, adding a decomposition-aware allocator did not beat equal split at equal simulations, and that its overhead was large.

### 7.3 An evaluation checklist for computation-allocation claims
1. **Zero-compute baseline.** Include an exact or no-simulation baseline; report what fraction of any gain disappears.
2. **Necessity gate.** Before comparing allocators, show that exact evaluation is infeasible or that simulation planners beat it by a preregistered margin.
3. **Preregister signs.** State the expected direction of every correlation or effect.
4. **Report components, not only ratios.** Scale-free ratios hide magnitude and degenerate at boundaries.
5. **Match tolerance to sample size.** Verify the estimator's error rate before fixing a tolerance.
6. **Equal end-to-end cost.** Compare at equal simulations and at equal end-to-end time, including allocator overhead.
7. **Report fairness and overhead.** Include allocation fairness and per-call latency.
8. **Disclose seed history.** Keep a ledger of every touched seed family.

### 7.4 Threats to validity
- **Synthetic testbeds.** Arena-N is a transparent finite-state abstraction and T1 is a small game; no external benchmark or human data was used.
- **Post-hoc analyses.** Section 6 was conducted after seeing the results; researcher degrees of freedom apply and conclusions are tentative.
- **Baseline coverage.** BMPS, dynamic VOC and an independent BAMCP implementation were not included; the IDS comparator is one-step; B8 is approximate.
- **Reference quality.** The H1 reference is numerical (2,000,000 draws), not analytic.
- **Equal-time study.** It measures allocator-call time only.
- **E3 history.** Two earlier attempts were retired without output, and sample sizes were chosen after observing runtime trouble.
- **Single team and AI-assisted development.** Code and drafts were produced with AI assistance and reviewed by the authors; independent expert review has not yet occurred.

---

## 8. Limitations and future work
A stronger study would (i) use a testbed in which exact evaluation is infeasible and pass a necessity gate, (ii) sample full trajectories under each posterior draw, (iii) allocate on R_comp and EVPI rather than on CRR, (iv) match the EVPI tolerance to the sample count or use a quadrature oracle, (v) compare with BMPS, dynamic VOC, canonical IDS and an independent BAMCP, (vi) include an external benchmark, and (vii) be preregistered afresh with a disjoint seed family. These changes would constitute a new study, not a re-analysis of this one.

---

## 9. Conclusion
A preregistered evaluation of a decomposition-guided THINK/PROBE/ACT framework and a shared-budget allocator failed all five of its confirmatory gates. Exploratory analyses point to plausible design-related explanations for part of the observed pattern: rollouts estimating a value available from posterior means, a hypothesis sign at odds with the framework’s directional intuition, a degenerate ratio index, and an estimator tolerance that was not matched to the tested sample-size grid. These post-hoc explanations do not establish how much of the confirmatory gaps they account for. We contribute the full record, the diagnosis, and a checklist for evaluating compute-allocation claims. We make no claim of novelty or superiority.

---

## Declarations
- **Data and code availability.** The repository contains all code, configurations, raw confirmatory outputs and the seed-use ledger. Freeze tag `prereg-freeze` (commit `e91c005f45640c2be91329a0c28a463a98d2396f`); final E3 amendment commit `c7299c6f6c5161652835984280017f322e322f67`; master-plan SHA-256 `c87ccd47477780c52edd32743353b5bfef6605b5ff6a04ac49ef70dbf0a3e9e6`. Section 6 is reproduced by `analysis/trackA_exploratory_analysis.py` using fresh synthetic RNG seeds recorded in `results/trackA_results.json`; it reads the P10 H5 held-out CSV and source modules but does not read or consume P9 test seeds.
- **AI assistance.** [Edit to match actual use and the venue's policy.] The software, analyses and drafts were produced with assistance from AI systems (ChatGPT and Claude); the authors are responsible for the content.
- **Ethics.** No human subjects or personal data were used. Human traces were not collected.
- **Conflicts of interest / funding.** [To be completed.]
- **Naming.** The repository codenames (AETHER, TRIAGE) are internal; both names are used elsewhere in the literature and are not part of the paper's claims.

---

## References (all must be verified before submission; see Appendix D)
[1] Russell, S. J. & Wefald, E. H. (1991). Principles of metareasoning. *Artificial Intelligence*, 49(1–3), 361–395. DOI: 10.1016/0004-3702(91)90015-C.
[2] Halpern, J. Y. & Pass, R. (2010). I don’t want to think about it now: decision theory with costly computation. In *Principles of Knowledge Representation and Reasoning: Proceedings of the 12th International Conference (KR 2010)*, 182–190. IEEE. ISBN 978-1-57735-451-2. (No DOI located in the official bibliographic records consulted.)
[3] Callaway, F., Gul, S., Krueger, P. M., Griffiths, T. L. & Lieder, F. (2018). Learning to select computations. *Proceedings of the 34th Conference on Uncertainty in Artificial Intelligence*, PMLR R16, 775–784.
[4] Hay, N., Russell, S., Tolpin, D. & Shimony, S. E. (2012). Selecting computations: theory and applications. *Proceedings of the 28th Conference on Uncertainty in Artificial Intelligence*, PMLR R10, 344–353.
[5] Tolpin, D. & Shimony, S. E. (2012). MCTS based on simple regret. *Proceedings of the 26th AAAI Conference on Artificial Intelligence*, 570–576. DOI: 10.1609/AAAI.V26I1.8126.
[6] Sezener, E. & Dayan, P. (2020). Static and dynamic values of computation in MCTS. *Proceedings of the 36th Conference on Uncertainty in Artificial Intelligence*, PMLR 124, 31–40.
[7] Lin, C. H., Kolobov, A., Kamar, E. & Horvitz, E. (2015). Metareasoning for planning under uncertainty. *Proceedings of IJCAI 2015*, 1601–1608. arXiv:1505.00399.
[8] Frazier, P. I., Powell, W. B. & Dayanik, S. (2008). A knowledge-gradient policy for sequential information collection. *SIAM Journal on Control and Optimization*, 47(5), 2410–2439. DOI: 10.1137/070693424.
[9] Russo, D. & Van Roy, B. (2018). Learning to optimize via information-directed sampling. *Operations Research*, 66(1), 230–252. DOI: 10.1287/opre.2017.1663.
[10] Guez, A., Silver, D. & Dayan, P. (2013). Scalable and efficient Bayes-adaptive reinforcement learning based on Monte-Carlo tree search. *Journal of Artificial Intelligence Research*, 48, 841–883. DOI: 10.1613/jair.4117.
[11] Carlin, A. & Zilberstein, S. (2012). Bounded rationality in multiagent systems using decentralized metareasoning. In *Decision Making with Imperfect Decision Makers*, Intelligent Systems Reference Library 28, 1–28. DOI: 10.1007/978-3-642-24647-0_1.
[12] Langlois, S. T., Akoroda, O., Carrillo, E., Herrmann, J. W., Azarm, S., Xu, H. & Otte, M. W. (2020). Metareasoning structures, problems, and modes for multiagent systems: a survey. *IEEE Access*, 8, 183080–183089. DOI: 10.1109/ACCESS.2020.3028751.
[13] Tuisov, A. (2026). Search as computation allocation. arXiv:2607.27871.
[14] Al Nazi, Z. & Dipta, S. R. (2026). TRIAGE: evaluating prospective metacognitive control in LLMs under resource constraints. arXiv:2605.13414.
[15] Goodman, J. & Lucas, S. (2020). Does it matter how well I know what you’re thinking? Opponent modelling in an RTS game. *2020 IEEE Congress on Evolutionary Computation (CEC)*, 1–8. DOI: 10.1109/CEC48606.2020.9185512. Preprint: arXiv:2006.08659.
[16] Uriarte, A. & Ontañón, S. (2016). Improving Monte Carlo tree search policies in StarCraft via probabilistic models learned from replay data. *AIIDE 2016*.
[17] Muppidi, A., Darwish, F., Cope, D., Henriques, J. F. & Foerster, J. N. (2026). Finding the time to think: learning planning budgets in real-time RL. arXiv:2606.26463.
[18] Massas, T. & Indelman, V. (2026). Scalable robust MCTS with anytime deterministic optimality guarantees. arXiv:2610.15461.
[19] Kowalski, J., Ciężkowski, A., Krzyżyński, A. & Winands, M. H. M. (2026). Dynamic resource allocation for ensemble determinization MCTS. arXiv:2607.13007.
[20] Sezener, C. E. (2018). *Computing the Value of Computation for Planning*. Master’s thesis, Computational Neuroscience, Technische Universität Berlin. arXiv:1811.03035 (author-uploaded thesis record).
[21] Bickford Smith, F., Kossen, J., Trollope, E., Van Der Wilk, M., Foster, A. & Rainforth, T. (2025). Rethinking aleatoric and epistemic uncertainty. *Proceedings of the 42nd International Conference on Machine Learning*, PMLR 267, 4345–4359.
[22] Frazier, P. I. & Powell, W. B. (2010). Paradoxes in learning and the marginal value of information. *Decision Analysis*, 7(4), 378–403. DOI: 10.1287/deca.1100.0190.

---

## Appendix A. Reproducing Section 6
```bash
pip install numpy scipy pandas matplotlib numba pyyaml pydantic
cd AETHER_Research
REPO=$PWD OUT=/path/to/TrackA_v2/results FIG=/path/to/TrackA_v2/figures python /path/to/TrackA_v2/analysis/trackA_exploratory_analysis.py
```
The script reads the P10 H5 CSV (`results/phase10/H5_HELDOUT_PHASE_DIAGRAM.csv`) and the read-only AETHER source modules. It uses fresh synthetic RNG streams, does not load P9 test-seed values, and writes the JSON, three CSV tables and three figures. All analyses are exploratory/post-hoc.

## Appendix B. Pointers to confirmatory records
`results/phase9/P9_RUN_INDEX.json` (hash-bound results), `results/phase9/P9_TEST_SEED_USAGE.json` (seed-use ledger), `prereg/prereg_v1.md` and `prereg/freeze_integrity.json` (protocol and hashes), `results/phase10/P10_CLAIM_LEDGER.json` (decision table), `docs/phase9/amendments/` (E3 amendments).

## Appendix C. Claims this paper does not make
It does not claim novelty or firstness; superiority of any controller; that CRR is a valid predictive index; that PROBE is beneficial; that BOCPD detects shifts; that exponential forgetting is a new method; or any generalization beyond the two synthetic testbeds.

## Appendix D. Pre-submission checklist for the authors
| Item | Status |
|---|---|
| Verify references [1]–[22] and correct metadata | Bibliographic metadata audit updated; [2], [15], [20] now resolved from proceedings/institutional/author records; see TSV |
| Read closest works ([3], [6], [13], [14], [17], [18]) and update Section 2 | Comparative reading notes and expanded distinctions added; external expert assessment still recommended |
| Confirm target venue scope, page limit, template, review model, indexing and dates | Not applicable until a venue is selected; author action required |
| Independent human expert review of regret definitions, CRR convention and H5 sign discussion | **Pending; AI adversarial review is not a substitute** |
| Faculty supervisor or co-author review; university IP and policy check | [ ] |
| Original E2/E3/E5 B1 reconstruction | Not possible from archived aggregates; no P9 replay permitted |
| Separate synthetic-state B1 diagnostic | Completed; exploratory/post-hoc only |
| Complete placeholders: author list, affiliations, funding, conflicts, AI-use statement | [ ] |
| Convert to the venue template; regenerate figures at required resolution | [ ] |


---

# Appendix C — Track B current state snapshot (source reproduction)

# AETHER Track B — Resume State

**Last updated:** 30 November 2026  
**Current stage:** Stage 1 implementation in progress; G1 not run.  
**Project root:** `TrackB/`

## Integrity baseline
- Combined P0–P11 + Track A v3 archive SHA-256: `79e310cc791c984ef557b8962cd25c27a97483af5cf702514310e1b63374a0eb`
- P0–P11 internal manifest: 417/417 files verified, 0 errors.
- Track A v3 internal manifest: 33/33 files verified, 0 errors.
- B0 package ZIP CRC: passed.
- Track A closeout ZIP CRC: passed.
- Original archives are unchanged. Reference extraction is read-only.

## Completed
- [x] Stage 0 directory layout, source archive verification, Python/dependency pins.
- [x] Definitions v2 and AI-only adversarial review (not independent human review).
- [x] Confirmatory-seed config guard; TrackB-local test passes.
- [x] Stage 1 source audit of T1 simulator and exact DP.
- [x] Deterministic exact-DP feasibility smoke tests H=4,8,16,32; outputs saved in `results/trackB/dev/benchmarks/t1_exact_dp_horizon_benchmark.json`.

## Stage 1 measured outcomes
- H=4: 715 reachable states, 0.0012 s, completed.
- H=8: 24,310 reachable states, 0.1116 s, completed.
- H=16: 2,042,975 reachable states, 8.1721 s, completed.
- H=32: timeout at 20 s; combinatorial count-vector count 350,343,565.
- These are machine/runtime-specific smoke-test observations, not universal performance claims.
- Stage 1 report: `docs/Stage1_report.md`.
- G1: **not run**. Arena-Deep heterogeneity interface and genuine Bayes-adaptive search planner are not yet implemented; G1 margins cannot yet be responsibly fixed from development variance.

## Gates and experiment integrity
- G0-AI: complete as AI-only review.
- G0-H: not complete; no independent human expert review.
- G1: not run (not passed, not failed).
- G2–G6: not run.
- No Track B experiment seeds generated or consumed.
- No confirmatory config or manifest exists.
- P9 seeds/raw results and P0–P11/Track A files have not been modified or replayed.

## Known design caveats
- Existing multi-step estimator is a fixed-continuation evaluator, not a full Bayes-adaptive tree-search planner.
- Existing T1 exact DP is a credible exact small-instance solver for the current repeated-game semantics, but Arena-Deep must be specified and semantically tested before using it as its oracle.
- Large-instance reference gaps are split-sensitive: an undershooting BA reference inflates EVPI_ref and deflates R_comp,ref by the residual gap when the PI reference is exact.
- Private RNG independence from actual hidden parameters still requires simulator/wrapper tests.
- Broad archived-source pytest collection failed at collection due to archived test import-path setup (`scripts` package not found); no archived test body or experiment ran. TrackB-local tests pass.

## Next action
Implement and test the Arena-Deep interface and genuine Bayes-adaptive planner in TrackB only. Do not run G1 until a committed gate spec exists with margins justified by development variance and practical significance. No confirmatory seeds before Stage 5 freeze. Stage 6 remains gated by the exact user reply `GO CONFIRMATORY` after STOP 1.


## Stage 1 implementation progress (30 November 2026)
- Added TrackB-local `src/triage_b/arena_deep.py` implementing a Dirichlet-context finite-horizon generative environment, independent environment RNG, heterogeneous agent specification (horizon/prior/stake/payoff), exact Bayes-adaptive DP, exact posterior-mean greedy B1 baseline, posterior-predictive greedy replanning rollout, and a full-trajectory posterior-draw root-action estimator.
- Added `tests/test_arena_deep.py`. TrackB-local test run: **6 passed** (Arena-Deep tests plus confirmatory-seed guard).
- The full-trajectory estimator samples an internal posterior model and simulates complete remaining-horizon trajectories, updating simulated counts and replanning after each simulated response. It does not receive the environment's `theta_star`.
- This is an initial finite testbed implementation, not yet a validated replacement for the planned Arena-Deep with all stateful/action constraints. The posterior-draw estimator currently uses a specified posterior-mean-greedy continuation; it is not being mislabeled as a complete BAMCP implementation.
- No G1 gate was run; no gate margins have been selected from confirmatory data. No seeds generated or consumed. G2–G6 remain unrun.


## Further Track B progress (30 November 2026)
- Added exact fixed-continuation evaluator `exact_b1_continuation_value` for calibrating the full-trajectory estimator; it is explicitly not the Bayes-adaptive optimal value.
- Added tests for planner interface non-leakage (no true-parameter/environment argument), explicit agent heterogeneity, and Monte Carlo calibration to the exact fixed-continuation target.
- Latest TrackB-local tests: **9 passed**.
- New Arena-Deep exact-DP benchmark saved: H4 715 states/0.0020 s; H8 24,310/0.1351 s; H16 2,042,975/11.9577 s. H32 not run on this new testbed.
- Development estimator calibration saved to `results/trackB/dev/arena_deep_estimator_calibration.json`; exact target 0.3625, estimates at M={100,500,2000,5000} were {0.2650,0.3340,0.31375,0.3440}; absolute errors {0.0975,0.0285,0.04875,0.0185}. Non-monotonic noise is reported, not concealed.
- These are development/prototype checks only. G1 remains not run; G2 remains incomplete because the full R_comp/EVPI estimator and reference-planner sensitivity ladder are not implemented.


## User authorization update (30 November 2026)
- User explicitly authorized proceeding without the literal `GO CONFIRMATORY` phrase and asked not to stop between stages. This supersedes the earlier user-level acknowledgement requirement for this project.
- Scientific integrity safeguards remain active: no seed replay, no hidden outcome changes, no claiming a failed gate passed, and no confirmatory claims without a frozen protocol and saved outputs.
- Added exact evaluators for (i) a forced root action followed by B1 replanning, (ii) B1 under a fixed revealed latent response matrix, and (iii) the known-theta optimal value. These are small-instance calibration oracles, not substitutes for a full Bayes-adaptive solver.
- Added a unit test comparing the exact fixed-continuation calculation and known-theta oracle. Final test command `pytest -q tests/test_arena_deep.py tests/test_confirmatory_seed_config_guard.py`: **10 passed**.
- A temporary incorrect expected value in the new test was caught and corrected; the final test suite passes.
- Stage 1 remains in progress. No G1–G6 gate is claimed passed; no confirmatory seed manifest exists and no confirmatory outcomes have been generated.


## Single-pass continuation update (30 November 2026)
- User reiterated that they authored the plan and authorizes all stages, including confirmatory work, without the literal `GO CONFIRMATORY` phrase. This authorization is accepted; the phrase is no longer treated as a user-permission blocker.
- Added `MultiAgentSpec` for a declared heterogeneous agent suite.
- Added `exact_decomposition_small`, which computes exact V_BA for the specified prior model, posterior-draw known-theta V_PI, supplied policy values V_A, EVPI, R_comp, R_total, and numerical closure. The docstring states that posterior averages depend on the supplied posterior draws and policy values must be independently evaluated.
- Added `marginal_value_per_cost`, a normalized allocation helper with a minimum-share floor and validation.
- Added test for decomposition closure and allocation floor. Final focused tests: **11 passed** (`tests/test_arena_deep.py` + `tests/test_confirmatory_seed_config_guard.py`).
- The test suite emitted a pytest cache permission warning; tests themselves passed.
- These additions do not constitute G1–G6 completion. In particular, allocation helper is not the final expected marginal R_comp reduction estimator, and no BMPS/dynamic VOC/canonical IDS/independent BAMCP implementation or parity audit is complete.
- No confirmatory seed manifest or confirmatory outcomes exist. No gate is represented as passed.


---

# Appendix D — Arena-Deep testbed specification (working source reproduction)

# Arena-Deep testbed specification — working design v1

**Status:** design and prototype; not yet accepted by G1. This document distinguishes implemented behavior from intended extensions.

## Purpose
Create a finite-horizon Bayesian decision problem in which computation can improve action selection because posterior-mean one-step greedy ignores the value of information and delayed consequences. The G1 gate tests whether a simulation-based planner beats B1 and a tuned depth-limited expectimax baseline on predeclared development cells.

## Current implemented core
`src/triage_b/arena_deep.py` implements a Bayesian contextual categorical response game:
- An agent selects one of K contexts/actions.
- Each context has an unknown categorical response distribution with a Dirichlet prior.
- The response is observed and updates only that context's posterior counts.
- Reward is the context/response payoff multiplied by the agent stake.
- Agent specification includes horizon, prior concentration vector, payoff matrix, and stake.
- Environment latent parameter `theta_star` and environment RNG are private to the simulator.
- Exact Bayes-adaptive DP is available for small finite instances.
- B1 selects the action with the largest exact posterior-mean immediate reward.
- A posterior-sampled trajectory estimator samples a private latent model and simulates complete remaining-horizon trajectories, updating simulated counts and replanning with B1 continuation.

## Important limitation of current core
The current response-game implementation does not yet include a distinct persistent world state, explicit information-gathering action with delayed payoff, learning-rate parameter, asynchronous agent readiness, deadlines, or a full contingent posterior-sampled tree-search planner. The full-trajectory estimator uses a fixed B1 continuation policy class. It must not be called BAMCP or described as a fully optimized posterior-sampling planner. The present code is a prototype, not the complete G1 testbed.

## Intended Arena-Deep v2 extension
- State: `(context_state, remaining_horizon, posterior_counts, public_history)`.
- Action families: exploit actions with immediate payoff; probe actions that incur a declared cost but reveal an observation about a context; delayed investment actions that alter future reward multipliers/state.
- Unknown parameters: independent or hierarchically coupled Dirichlet categorical response rows; all priors and concentration parameters in config.
- Information: only real observations update the real posterior. Simulated observations remain private to the planner.
- Delayed payoff: an investment action changes future state/reward, making a multi-step lookahead necessary.
- Heterogeneity: per-agent stake, prior concentration, horizon, response learning-rate (if non-conjugate adaptation is added, its update rule must be specified), and context count.
- Allocation extension: agents have readiness times and deadlines; the allocator chooses computation shares subject to a total budget and minimum-share floor. The single-agent necessity gate must pass before allocator hypotheses are tested.

## Exact oracle
The exact DP is authoritative only for the exact state/action/observation/reward semantics implemented in the same testbed. Reuse of T1ExactDP is a calibration comparison, not an oracle for Arena-Deep unless a state/action/reward isomorphism is proved. Exact DP horizon feasibility is measured empirically.

## G1 comparison design
- B1: exact posterior-mean immediate reward greedy at every real decision.
- Expectimax: depth-d posterior-predictive expectimax with a declared terminal evaluator; depth and evaluator tuned only on development roots.
- Simulation planner: must use a clearly stated contingent policy class and full-trajectory posterior sampling; planner-private randomness independent of the actual latent environment.
- Independent evaluation: all returned policies evaluated on held-out environment randomness, not trajectories used for selection.
- Primary metric: normalized decision regret `(V_BA - V_policy)/(payoff_range * horizon)` on exact instances.
- No G1 results exist as of this version.

## Design status
G1 is not run. Before G1: complete v2 stateful testbed, implement genuine posterior-sampled planning or state the restricted class precisely, implement expectimax, generate development roots from fresh entropy, freeze tuning budget, run non-leakage/determinism/correctness tests, then execute the prewritten G1 gate.


---

# Appendix E — Track B gate specification (working source reproduction)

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


---

# Appendix F — Track B Stage 1 redesign log (working source reproduction)

# Stage 1 development redesign log

## Redesign 1 — 2026-11-30 — common random numbers + higher simulation budget

**Trigger:** Initial held-out development G1 evaluation did not meet the predeclared margin. Posterior-sampled planner improvements were negative versus B1 (-0.02040) and tuned expectimax (-0.02517); both paired cluster intervals crossed zero. These values are from `results/trackB/dev/g1_development_evaluation.json`.

**Change made before rerun:** (1) use common random-number seeds across candidate root actions within a planner decision to reduce Monte Carlo comparison noise; (2) increase the two planner tuning configurations from 32/64 to 128/256 trajectories per candidate action. Expectimax keeps the same two configurations (depth 1 and 2). Tuning and held-out root partitions remain unchanged. Gate margin δ_nec=0.02 and inference remain unchanged.

**Rationale:** The first run suggests simulation variance and/or continuation-policy quality may be limiting the planner. Common random numbers and a larger but still finite budget address variance without changing the estimand or gate threshold.

**Status:** redesign 1 declared before rerun; results pending.

## Redesign 2 — 2026-11-30 — increase trajectory budget

**Trigger:** Redesign 1 improved tuning-root macro reward but the held-out G1 improvements remained below zero versus B1 (-0.00781) and expectimax (-0.01259); both paired cluster intervals included zero.

**Change made before rerun:** retain the common-random-number comparison and increase the two posterior-sampled planner configurations to 512 and 1,024 full trajectories per candidate action. Expectimax retains depths 1 and 2. Tuning/evaluation partitions and gate margin remain fixed.

**Rationale:** Test whether the negative held-out point estimate is driven by Monte Carlo action-ranking noise. This is a development-only budget change within the declared redesign allowance, not a change to the gate threshold.

**Status:** redesign 2 declared before rerun; results pending.

**Execution note for redesign 2:** the first background attempt was interrupted by the execution environment before it wrote or exposed any outcomes. It was terminated without reading intermediate metrics. The development roots remain development-only and were reused. Before retrying, per-agent seed derivation was corrected to use a stable SHA-256-derived agent-specific stream; the same derived stream is paired across methods for that agent, while agents no longer share RNG streams. The retry is explicitly a pilot, not a formal G1 run, because the required persistent state/probe/delayed-payoff semantics remain absent.

## Stateful Arena-Deep v2 testbed design — 2026-11-30

The response-game pilot was not eligible for G1 because it lacked explicit persistent state, probe actions, and delayed rewards. A separate v2 testbed was implemented before a formal G1 attempt. It has Beta-Bernoulli unknown context success rates; `probe` pays a cost and returns an observation; `invest` pays a cost and sets a persistent investment bit; `harvest` returns a state-dependent success reward and an observation. Exact Bayes-adaptive DP, B1, depth-d expectimax, and a posterior-sampled full-trajectory planner with private sampled-model DP continuations are implemented in `src/triage_b/arena_deep_stateful.py` and `src/triage_b/posterior_sampling_stateful.py`. Gate design v2 was written to `gate_spec.md` before the v2 run.

The first v2 runner launch was stopped before any outcomes were written or inspected because the gate-spec v2 block had not yet been committed. It consumed no confirmatory seeds and did not count as a G1 run. The same development roots remain valid for the corrected rerun.

**Chunking correction:** a second v2 launch was terminated before results were inspected because it did not yet checkpoint each agent/root/config result. The corrected runner `scripts/run_g1_stateful_chunked.py` writes an atomic JSON checkpoint after every completed task and resumes by skipping completed keys. It uses the same development-only root partition and unchanged gate spec.


---

# Appendix G — P0–P11 release manifest and decision record

## Release manifest

# AETHER P0–P11 integrated research release

**Release date:** 29 November 2026  
**Repository/package code version:** `aether-research` 1.8.0 (the frozen P8 software version; post-freeze research outputs are added without mutating the frozen source/runtime snapshot)  
**Final release tag:** `p0-p11-integrated-2026-11-29`  
**P8 freeze tag:** `prereg-freeze`  
**P9 amendment tag:** `p9-amendment-e3-v2`

## Included

- Complete P0–P7 implementation, development evidence, reports, and archived source snapshots.
- P8 frozen operational preregistration, exact confirmatory seed manifest, source/config/runtime integrity record, and freeze report.
- P9 E1–E7 confirmatory outputs, result index, seed-use ledger, E3 amendment history, and final execution report.
- P10 cross-phase analysis, machine-readable hypothesis/claim ledger, Pareto and phase-diagram CSVs, recovery confidence intervals, and figures.
- P11 related-work/novelty/name audit, search log, and BibTeX references.
- Frozen master plan, byte-identical to the approved SHA-256 recorded in the project status and P8/P9 manifests.
- Git metadata and tags are included in the archive so `prereg-freeze` and P9 amendment provenance remain inspectable.

## Scientific status

P9 is complete as an execution phase. H1–H5 do not pass their registered primary gates. E6 shows a bounded forgetting benefit on four synthetic shift regimes; BOCPD alarm detection fails at the registered threshold. P10 records these outcomes without post-hoc tuning. P11 finds substantial prior art and a direct TRIAGE name collision. The current work is not ready for a full algorithmic superiority paper; a narrower empirical/negative-results framing requires independent expert review and external benchmark validation.

## Verification

The release test suite, phase-0 integrity checks, runtime lock checks, byte-identical master-plan check, P8 freeze hashes, P9 result hashes, and P10-to-P9 provenance binding are required to pass before distribution. See `TEST_RESULTS.txt`, `SHA256SUMS.txt`, and the phase-specific reports.


## Owner decision record

# AETHER owner decision record — 28 November 2026

**Project:** AETHER  
**Framework:** TRIAGE — Think, Probe, or Act  
**Authority:** owner-approved decisions in the project conversation on 28 November 2026  
**Master plan:** `source/TRIAGE_Master_Plan_v1.md` remains byte-identical and unchanged.

This record formalizes the owner's approval of the CRR convention, Arena-N KG estimator variant, P5 precision handling, and the additional P3/P4 development investigations. It supplements rather than rewrites the original master plan. All new empirical work described here uses development seeds only.

## D1. CRR edge-case convention — approved and implemented

Use the same operational convention in T1/P2 and Arena-N/P4:

\[
CRR_{op}=\frac{R_{comp}}{R_{comp}+\max(0,EVPI_{raw})}.
\]

- Preserve raw EVPI for diagnostics.
- Clip only negative finite-sample EVPI to zero for operational CRR and emit `negative_finite_sample_evpi_clipped`.
- Negative computational regret is an invalid estimator result and raises; it is not clipped.
- If both operational components are zero, return operational CRR=0 with `zero_total_regret`. This is an engineering fallback for an undefined mathematical 0/0 ratio.
- Otherwise calculate CRR from the operational components.

Implementation: `src/aether/estimators/uncertainty.py` is the shared helper; P4 imports `crr_diagnostics` rather than reimplementing edge handling. P5 obtains CRR through P4's shared decomposition.

## D2. KG estimator variant — approved and implemented

The canonical Arena-N KG is the Monte-Carlo estimate of one-batch expected improvement in the best posterior-predictive sample-mean action value, under the posterior-predictive categorical outcome distribution. The Gaussian closed-form expression in the master plan remains a reference/approximation; equivalence is not claimed.

An exact enumerator for the same finite-batch sample-mean estimator is implemented for batch sizes up to six. It is used as a small-instance validation/reference path. It is **not** a full Bayesian posterior-update KG and does not establish equivalence to the Gaussian formula.

The exact-vs-MC calibration is recorded in `results/phase4/P4_DEVELOPMENT_INVESTIGATION.json` and `docs/phase4/PHASE4_DEVELOPMENT_INVESTIGATION_REPORT.md`. P5 exposes the exact option through its allocator API, but historical P5 results remain the MC configuration that generated them.

## D3. P5 precision — approved secondary absolute precision rule

Retain the original relative target (95% CI half-width ≤ 10% of observed effect) in the historical report. It remains unmet at N=4 and N=16. For practical development-stage precision qualification, add a secondary absolute target:

- Normalize regret differences by the Arena-N payoff range, 7 (= 4 − (−3)).
- Require a 95% paired-bootstrap CI half-width ≤ 0.01 normalized regret units (0.07 raw payoff units).
- Use the conservative half-width: the larger distance from the point estimate to either CI endpoint.
- Do not treat precision as evidence of a nonzero effect or superiority.

The existing P5 paired intervals meet this absolute target at all N. N=4 remains inconclusive because its CI includes zero. N=16 favours global over equal split in this development sample, but not reliably over per-agent adaptive allocation. No test seeds were used and no confirmatory claim is made.

The 0.02 normalized non-inferiority margin remains a separate hypothesis-decision margin, not a precision target; it is not applied to the P5 H3 comparison in this reanalysis.

## D4. P3 broader prediction-relevance experiment — completed

A development-only experiment now covers 12 policies × 8 state strata and 360 paired trajectories (30 seeds per policy). In the state grid, 86 policy-state cells selected different actions under the exact policy oracle and uniform model; all 86 favoured the oracle. Ten cells were ties where both selected the same action. The paired trajectory comparison favoured the oracle overall, although the mixed-stochastic policy's per-policy interval crosses zero. This is an exact-policy oracle benchmark, not a learned-predictor generalization result.

See `docs/phase3/PHASE3_BROADER_RELEVANCE_REPORT.md` and `results/phase3/P3_BROADER_RELEVANCE_RESULTS.json`.

## D5. P4 controlled THINK investigation — completed

A paired development investigation isolates CRR discount power, exact-vs-MC finite-batch KG, and the cost threshold λ, with B5/B6 comparisons. The investigation revealed that CRR discount magnitude does not affect the stop decision in budget-constrained mode when CRR is positive; the earlier pilot therefore did not isolate CRR's stopping effect. The corrected CRR ablation uses cost-penalised mode.

No P4 superiority claim is made. The no-CRR ablation was worse than the canonical CRR-MC reference in this development sample; exact KG and MC KG were similar; threshold sensitivity remains inconclusive. The λ=0.02 setting is an investigation reference, not a frozen protocol value.

See `docs/phase4/PHASE4_DEVELOPMENT_INVESTIGATION_REPORT.md` and `results/phase4/P4_DEVELOPMENT_INVESTIGATION.json`.

## D6. P5 KG-noise sensitivity — completed as a small development pilot

A paired N=4 pilot compared MC32 with exact batch-size-four KG on five scenario seeds per policy, four policies and eight decision epochs. Simulation budgets were preserved. Exact enumeration was substantially slower (about 2.00 s vs 0.060 s per global allocator run in this environment), while paired regret intervals were wide and included zero. This is not enough to choose a new P5 estimator. Historical P5 results remain MC32; future sensitivity should include MC128/256 and larger-N subsets. See `docs/phase5/P5_KG_ESTIMATOR_SENSITIVITY_REPORT.md`.

## D7. Protocol and data boundaries

- Frozen test seeds remain untouched.
- The preregistration remains a draft; no preregistration freeze is implied.
- The authoritative master plan is not modified.
- Historical P5 result chunks are immutable. The exact fixed-budget source snapshot is retained under `archive/phase5_source_snapshot/`; the historical wall-clock runner's source hash is recorded, but its exact source file was not retained in the original artifacts.
- Development findings can inform a future preregistration but cannot be used to tune on or make claims about the frozen test set.

## D8. P6 PROBE implementation interpretation and evidence boundary

P6 implements the master-plan PROBE rule on the approved T1 contextual-Dirichlet
model. The observation is action-conditioned: selecting action/context `p`
selects posterior row `theta[p]`, and observing response `b` reweights posterior
particles by `theta[p,b]`. If effective sample size falls below `M/4`, the
implementation draws fresh samples from the conjugate posterior after that
response.

`H_eff` counts only decisions after the current probe action and is capped by
the number of such future decisions. The development configuration uses a
uniform context-frequency proxy of 1/3 and reports scale sensitivity. This is a
bounded implementation of the stated heuristic, not a learned reuse model.

The P6 probe-value Q uses the exact one-step conditional `Q_a(theta)` convention
from the T1 P2 estimator. It is not silently described as the multi-step
fixed-continuation value. B8 is a compact posterior-sampling MCTS baseline with
a posterior-mean greedy rollout and robust-child root recommendation; its
current 256-simulation budget is not claimed to be a fully calibrated reference
implementation.

The 64-seed P6 run is development-only. It measures paired regret against the
exact T1 DP and reports EVPI/H_eff routing associations. All PROBE regret
intervals include zero, so no regret-superiority claim is made. The P6 API is
T1-specific; it is not yet connected to Arena-N/P5. These are implementation
and reporting boundaries, not changes to the frozen hypothesis, metric,
environment, margin or test-seed protocol.

See `docs/phase6/P6_PROBE_DEVELOPMENT_REPORT.md`,
`results/phase6/P6_PROBE_DEVELOPMENT_RESULTS.json`, and
`docs/PHASE0-6_SYNC_AUDIT.md`.


---

# Appendix H — Source and integrity notes

- P0–P11 and Track A v3 source archives are preserved under `TrackB/reference/` and treated as read-only.
- Recorded verification: 417/417 internal P0–P11 files and 33/33 Track A v3 files matched their manifests.
- P9 raw results and seed ledger must not be modified or replayed.
- Track B is a separate workstream with its own code, configs, seeds, results, manifests, gate reports, and hashes.
- All numeric claims in the final paper must be traceable to a saved result file and a frozen analysis script.
- This dossier is a generated writing aid. It does not supersede the original repository, preregistration, run index, seed ledger, or source manuscripts.

---

# PART II — COMPLETE RESEARCH-PAPER AUTHORING PACKAGE

> **Purpose of this part:** turn the project dossier above into the material needed to write, format, review, and submit a research paper. This is an authoring package, not a claim that every section is already submission-ready. It distinguishes (i) results already present in the P0–P11/Track A record, (ii) Track B work that is still pending, and (iii) author-, institution-, venue-, and human-review information that must be supplied before submission.

## 10. Recommended paper identity

### 10.1 Working title

**AETHER: Decomposing Decision Regret into Information and Computation Costs for Adaptive Planning under Shared Budgets**

Alternative, more conservative title:

**Separating Information-Limited and Computation-Limited Decision Regret in Bayesian Planning**

Use the first title only if the paper retains the AETHER umbrella and the complete scope is accepted by the authors. Use the second if the final paper is primarily a methods-and-evaluation paper. The title must be revisited after Track B: do not imply that multi-step planning or shared-budget allocation was validated if the corresponding gates do not pass.

### 10.2 Author and affiliation block — fill in before submission

- Author 1: `[Full legal/preferred publication name]`
- Author 1 affiliation: `[Department, School/College, University, City, Country]`
- Author 1 email: `[Corresponding author email]`
- Additional authors: `[Names, affiliations, emails, in agreed author order]`
- Corresponding author: `[Name and email]`
- ORCID identifiers: `[Add only if authors have them]`
- Equal contribution statement: `[If applicable; otherwise omit]`
- Present address: `[Only if required]`

**Authorship rule:** include only people who meet the target venue's authorship criteria and have approved the final manuscript. Agree author order and contribution statements with all contributors. Do not infer or invent names, affiliations, emails, ORCIDs, or contributions.

## 11. Abstract package

### 11.1 Provisional integrated abstract — safe to use before Track B is complete

> **Abstract—** Decision-making agents operating under limited computational budgets face two distinct sources of decision loss: uncertainty about the environment and insufficient computation to identify the best action under the current information. Treating these sources as one undifferentiated regret can obscure whether an agent should compute more, acquire information, or act. This paper develops AETHER, a framework for separating information-limited and computation-limited decision regret and organizing the resulting decisions through TRIAGE: THINK, PROBE, or ACT. The framework defines expected value of perfect information, computational regret relative to a specified computational policy, and a normalized Compute Reducibility Ratio (CRR), while stating the assumptions required for an additive regret decomposition. The project evaluates the framework through a sequence of exact-oracle and simulated decision experiments. In the registered P0–P11 evaluation, all five primary hypotheses concerning estimator tolerance, THINK non-inferiority, global shared-budget allocation, PROBE performance, and CRR's predictive direction were not supported. The forgetting experiment produced a bounded positive result in four synthetic shift regimes, while the posterior-sample sensitivity experiment did not show the registered monotonic improvement. A subsequent scientific audit narrows the claims, identifies one-step settings in which posterior-mean action values can be computed directly, and clarifies estimator and interpretation limitations. A follow-on Track B study is specified to test genuinely stateful multi-step Bayesian planning, estimator calibration, and allocation headroom under a redesigned testbed; its confirmatory status and results remain pending. The evidence therefore supports a carefully qualified decomposition and experimental framework, not a claim that the proposed compute-allocation or stopping policies have already demonstrated general superiority.

**Important:** this abstract is deliberately honest about the current evidence. After Track B is finished, replace the final two sentences and update all numerical summaries from the frozen analysis outputs. Do not turn planned Track B work into completed results.

### 11.2 Abstract fields to complete after final analysis

- Word limit: `[Target venue limit]`
- Required structure: `[Unstructured / Background-Methods-Results-Conclusion]`
- Exact sample counts: `[Number of independent seed roots, agents, episodes, instances]`
- Primary effect estimates and confidence intervals: `[Populate from final result files]`
- Runtime and compute budget: `[Populate with hardware/software and full end-to-end measurement]`
- Track B disposition: `[Not run / failed / passed / partially completed, with gate identifiers]`

### 11.3 Keywords

Bayesian decision-making; value of information; rational metareasoning; computational regret; Bayesian adaptive planning; adaptive computation; information gathering; multi-agent resource allocation; non-stationary environments; reproducible simulation.

Check the venue's keyword count and controlled vocabulary.

## 12. Full manuscript structure and writing plan

The following is the recommended paper order. It is intentionally more conventional than the project workstream order. P0–P11 and Track A are the research history; they should not appear as eleven separate paper sections unless the venue explicitly requests a project report.

### Front matter

1. Title.
2. Author names and affiliations.
3. Abstract.
4. Keywords.
5. Optional graphical abstract/highlights if required by the venue.

### 1. Introduction

**Purpose:** establish the decision problem, explain why the distinction between information and computation matters, state the research questions, and preview the actual evidence.

Recommended paragraph sequence:

1. **Setting:** introduce agents that must select actions while facing both uncertainty about an opponent/environment and finite computational resources.
2. **Two sources of loss:** distinguish uncertainty that could be reduced by information from decision error that could be reduced by additional computation under current information.
3. **Why conflation is costly:** explain that more search and more information are different interventions with different costs and deadlines.
4. **Research gap:** position the work against value-of-information, rational metareasoning, Bayesian adaptive planning, information-directed methods, and multi-agent metareasoning. State a narrow gap only after the references have been checked and the related-work comparison has been updated.
5. **Proposed framework:** introduce the formal decomposition and TRIAGE's THINK/PROBE/ACT decision vocabulary.
6. **Research questions:** use the questions below.
7. **Contributions:** list only claims supported by proofs, implementation tests, or experiments.
8. **Results preview:** summarize the P9 outcomes honestly, including failed hypotheses and the bounded forgetting result; identify Track B as pending unless it has been completed and analyzed.
9. **Paper roadmap:** one sentence describing the remaining sections.

**Research questions (recommended wording):**

- **RQ1:** Under what assumptions can total decision regret be separated into an information-limited component and a computation-limited component?
- **RQ2:** How accurately can the proposed estimators recover the corresponding quantities as computational effort increases?
- **RQ3:** When does adaptive computation stopping preserve decision quality relative to a high-compute reference?
- **RQ4:** Can a shared compute allocator improve aggregate decision quality over equal allocation under heterogeneous agents and equal total budgets?
- **RQ5:** Does CRR predict the benefit of additional computation on held-out instances?
- **RQ6:** How do the conclusions change under non-stationarity and, in Track B, persistent state and delayed consequences?

**Do not claim:** that AETHER is the first framework, universally optimal, state of the art, or proven to outperform established methods. Such claims require a fresh, comprehensive literature review and direct matched comparisons.

### 2. Related work

Organize this by problem family, not by a list of papers.

#### 2.1 Value of information and Bayesian decision theory
Explain expected value of sample/perfect information, posterior-predictive decisions, and the distinction between learning the latent environment and optimizing under a posterior.

#### 2.2 Rational metareasoning and value of computation
Discuss computation as an action with cost, metalevel decision processes, stopping, and value-of-computation approximations. Explicitly compare the proposed \(R_{\mathrm{comp}}\) and THINK rule with established VOC/KG methods.

#### 2.3 Information-directed and active information gathering
Discuss IDS and related information-gathering policies. Explain whether PROBE's objective is equivalent, approximate, or materially different. Do not call PROBE IDS unless it implements the canonical method.

#### 2.4 Bayesian adaptive planning and Monte Carlo tree search
Discuss Bayes-adaptive MDPs, posterior sampling, BAMCP, expectimax, Monte Carlo planning, and the distinction between a full contingent planner and a posterior-draw/fixed-continuation approximation.

#### 2.5 Multi-agent metareasoning and computation allocation
Discuss shared computational budgets, parallel metareasoning, scheduling, fairness, throughput, and equal-budget comparisons.

#### 2.6 Non-stationary Bayesian inference
Discuss exponential forgetting, change-point detection/BOCPD, reset strategies, and the limitations of synthetic shift environments.

#### 2.7 Positioning and distinction
Include a table with columns: prior work; decision setting; uncertainty model; computation model; information acquisition; shared-budget allocation; guarantees/assumptions; difference from AETHER; implementation used in this paper. Populate it with verified references and exact implementation facts.

**Related-work integrity checklist:**
- [ ] Search the current literature through the submission date.
- [ ] Read the primary papers, not only abstracts or secondary summaries.
- [ ] Verify author names, title, venue, year, pages, DOI/arXiv identifier.
- [ ] Add the closest methods, not only supportive citations.
- [ ] Distinguish mathematical similarity from implementation equivalence.
- [ ] Include negative/contrary evidence where relevant.
- [ ] Re-run the novelty/collision search for “AETHER” and any acronym expansion.
- [ ] Have a human domain expert review the positioning.

### 3. Problem formulation and notation

Define the decision setting before presenting the method.

A latent environment parameter is \(\theta \in \Theta\), observed data/history is \(D\), and the available action set is \(\mathcal A\). The posterior is \(p(\theta\mid D)\). Let \(Q(a,\theta)\) denote the value of action \(a\) in environment \(\theta\), with a clearly stated perspective, horizon, reward convention, and whether costs are included.

The posterior-predictive value of an action is:

\[
\bar Q(a\mid D)=\mathbb E_{\theta\mid D}[Q(a,\theta)].
\]

The posterior-predictive Bayes action is:

\[
a_{\mathrm{Bayes}}(D)\in\arg\max_{a\in\mathcal A}\bar Q(a\mid D).
\]

State whether ties are broken deterministically or randomly. Define all stochasticity: latent-world sampling, action/outcome randomness, posterior sampling, simulation randomness, and policy randomness. State which random streams are independent.

### 4. Formal framework

#### 4.1 Expected value of perfect information

\[
EVPI_\theta(D)=
\mathbb E_{\theta\mid D}\left[\max_{a\in\mathcal A}Q(a,\theta)\right]
-\max_{a\in\mathcal A}\mathbb E_{\theta\mid D}[Q(a,\theta)].
\]

Explain that this is the expected gain from learning \(\theta\) perfectly before acting, relative to acting optimally under the current posterior. Specify whether the perfect-information action is allowed to condition on the same latent parameter used to generate the payoff.

#### 4.2 Computational regret

For a computational policy \(\pi_c\) that returns an action \(a_c\), define:

\[
R_{\mathrm{comp}}(\pi_c;D)=
\max_{a\in\mathcal A}\mathbb E_{\theta\mid D}[Q(a,\theta)]
-\mathbb E[Q(a_c,\theta)\mid D,\pi_c].
\]

The expectation must include the policy's internal randomness and any evaluation randomness under the declared coupling. State the computational budget, algorithm, stopping condition, and action-selection rule. Do not compare policies at unequal budgets unless the comparison explicitly concerns a budget-quality curve.

#### 4.3 Additive decomposition and its assumptions

The familiar identity

\[
R_{\mathrm{total}}=EVPI_\theta(D)+R_{\mathrm{comp}}(\pi_c;D)
\]

is valid only under the exact definitions and conditional-independence/averaging conditions used in the derivation. In particular, the computational action-selection process must not introduce an unaccounted dependence between the latent \(\theta\) and the selected action. If the planner samples a posterior parameter and selects an action using that same sample, the simple decomposition cannot be applied unchanged.

The paper must include:
- a formal proposition with complete assumptions;
- a line-by-line proof;
- a counterexample or explanation for the failure mode when the assumptions are violated;
- the exact estimand used by every experiment;
- a statement of whether the decomposition is exact, estimated, or used as an approximation in each testbed.

**Do not write “we prove the decomposition generally” unless the proof covers the actual policy class.** Track A's audit explicitly narrowed this claim.

#### 4.4 Compute Reducibility Ratio

\[
CRR(D,\pi_c)=
\frac{R_{\mathrm{comp}}(\pi_c;D)}
{R_{\mathrm{comp}}(\pi_c;D)+EVPI_\theta(D)}
\]

when the denominator is strictly positive.

Explain:
- it is a relative allocation diagnostic, not an absolute value-of-computation measure;
- it is undefined at \(0/0\);
- it is unstable when total regret is close to zero;
- a ratio can hide the absolute magnitude of both components;
- finite-sample estimates may be noisy or negative;
- any clipping is an operational convention and must not be confused with the mathematical estimand;
- report EVPI and \(R_{\mathrm{comp}}\) separately alongside CRR.

#### 4.5 TRIAGE decision logic

Describe:
- **THINK:** spend compute to improve the action estimate; stop when the expected marginal improvement is not worth the marginal compute cost or the deadline/budget binds.
- **PROBE:** acquire an observation that may change a later action; account for observation cost, delay, and action-conditioned value.
- **ACT:** execute the current posterior-predictive best action when additional computation/information is not justified or cannot be completed in time.

Give the exact implemented rules, thresholds, tie-breaking, budget handling, fallback behavior, and pseudocode. Avoid presenting a conceptual policy as if it were the exact implementation.

### 5. Algorithms

Include numbered pseudocode for each method actually evaluated. The manuscript should include, at minimum:

- Algorithm 1: AETHER regret decomposition and estimand computation.
- Algorithm 2: THINK stopping rule.
- Algorithm 3: PROBE information-gathering rule.
- Algorithm 4: shared-budget allocator.
- Algorithm 5: forgetting/update rule, if it is retained as a contribution.
- Algorithm 6: Track B stateful posterior-sampled planner, only after its implementation and gate results are finalized.

Each algorithm must specify inputs, outputs, initialization, loop invariant or state transition, stopping rule, complexity discussion, and failure/fallback behavior. Use the implementation's actual variable names only when helpful; define all symbols in the paper.

#### 5.1 Required algorithm reporting table

| Algorithm | Input | Output | Per-decision compute cost | Hyperparameters | Randomness | Fallback |
|---|---|---|---|---|---|---|
| THINK | Posterior/state, candidate actions, budget/deadline | Action and compute decision | `[measure]` | `[list]` | `[list]` | `[exact implementation]` |
| PROBE | Posterior/state, probe set, costs | Probe or act | `[measure]` | `[list]` | `[list]` | `[exact implementation]` |
| Allocator | Agent states, total budget | Per-agent compute shares | `[measure]` | `[list]` | `[list]` | `[equal split or actual]` |
| Forgetting | Prior counts/history, update | Updated posterior state | `[measure]` | \(\lambda\), detector settings | `[list]` | `[actual]` |
| Track B planner | Stateful environment, posterior, horizon, M | Root action | `[measure]` | `[frozen settings]` | `[list]` | `[actual]` |

### 6. Experimental methodology

This section must be detailed enough for an independent group to reproduce the experiments.

#### 6.1 Testbeds

**T1 — exact-oracle repeated Bayesian game.** Define the state, action set, observation model, latent response probabilities, prior, posterior update, reward, horizon, and exact dynamic-programming recursion. State which horizons are tractable and the number of reachable states for each reported run.

**Arena-N — asynchronous multi-agent testbed.** Define boss/player actions, reward perspective, payoff range, opponent families, contexts, deadlines/readiness, compute budget, fallback behavior, and episode lifecycle. Explain what is simulated versus learned and what generalization is not claimed.

**Arena-Deep / Track B — stateful extension.** Include the final state/action/observation model only after the specification is frozen. It must explicitly define persistent state, delayed payoff, probe/invest/harvest action semantics, agent heterogeneity, learning-rate/pseudo-count update, horizon, costs, and terminal value. Distinguish the exact oracle from approximate planners.

#### 6.2 Baselines and oracle hierarchy

Use a baseline table with:
- method name;
- source paper or canonical algorithm;
- exact implementation variant;
- code/version;
- tuning budget;
- simulation budget;
- stopping rule;
- whether it is an exact oracle, diagnostic upper bound, approximate planner, or heuristic.

Potential baselines from the project plan include posterior-mean greedy, exact Bayes-adaptive DP on tractable instances, expectimax, high-compute reference, equal split, entropy-proportional, round-robin, per-agent adaptive, IDS, dynamic VOC, BMPS, and canonical BAMCP. Include only methods actually implemented and fidelity-audited. If a baseline is absent, say so; do not relabel a proxy as the canonical method.

#### 6.3 Metrics

Define every metric mathematically and identify the unit of analysis:
- expected return / reward;
- normalized regret;
- EVPI;
- computational regret;
- total regret and decomposition closure error;
- CRR;
- estimator bias, RMSE, MAE, and confidence interval;
- number of simulations / expansions / model evaluations;
- wall-clock latency (full end-to-end, not only allocator-call time);
- deadline misses;
- throughput;
- fairness (state the index, e.g. Jain's index, and the population);
- calibration;
- adaptation/recovery after shifts;
- compute cost and probe cost.

For normalized regret, state the denominator and prove it is positive for every evaluated configuration. In Track B v3, the intended denominator includes payoff range and horizon; use the final gate's exact formula.

#### 6.4 Experimental protocol

Report:
- operating system, CPU, RAM, accelerator if any;
- Python/runtime/compiler versions;
- package versions and lockfile;
- source commit and SHA-256 hashes;
- all configuration files;
- seed generation and seed registry;
- development/validation/confirmatory split;
- whether seeds are paired across methods;
- number of independent seed roots and nested replications;
- tuning search space and tuning budget;
- selection rule and held-out evaluation rule;
- handling of timeouts, crashes, missing values, and invalid runs;
- checkpointing and resume behavior;
- stopping criteria;
- pre-registration and amendments;
- all exclusions with reasons.

The experimental unit is the independent seed root where agent/episode outcomes are nested. Do not treat nested episodes as independent observations.

#### 6.5 Statistical analysis

Pre-specify:
- primary estimands;
- direction of benefit;
- practical significance margins;
- confidence interval construction;
- bootstrap clustering unit and replicate count;
- randomization/permutation test where used;
- multiple-comparison correction;
- power analysis;
- missing-data policy;
- robustness/sensitivity analyses;
- exploratory versus confirmatory labels.

The P9 record includes registered hypotheses H1–H5 that failed and a bounded E6 positive result. Reproduce the registered test and correction exactly. Do not select a different test after seeing the outcome and then present it as confirmatory.

### 7. Results

The Results section should be written from saved output files, not reconstructed from memory. Use this order:

1. Integrity and implementation validation.
2. Testbed/oracle validation.
3. Estimator calibration and decomposition closure.
4. THINK quality-compute trade-off.
5. PROBE versus ACT and information baselines.
6. Shared-budget allocation comparisons.
7. CRR predictive validity.
8. Non-stationarity and recovery.
9. Sensitivity to posterior sample count.
10. Track B necessity/calibration/allocation/runtime gates, if completed.
11. Robustness checks and ablations.

#### 7.1 Results already supported by the current P0–P11 record

These may be included with citations to the project artifacts and exact tables/figures from the raw results:

- P9 E1/H1 did not meet the registered EVPI estimator tolerance of 0.01 at any tested \(M\in\{4,8,16,32,64\}\); at \(M=64\), reported RMSE was 0.01783.
- P9 E2/H2 failed the registered THINK non-inferiority criterion: THINK regret 0.16892 versus 0.13654 for the 512-simulation reference; paired difference +0.03238, 95% CI [0.01035, 0.05532], with one-sided upper bound 0.05169 exceeding \(\delta=0.02\). THINK used 11.76 simulations per decision versus 48 for B4–B7. The compute reduction did not satisfy the quality gate.
- P9 E3/H3 did not establish global allocator superiority over equal split. Equal split had lower regret at \(N=16,64,256\); \(N=4\) was inconclusive. The expected monotonic advantage growth was not observed. Fairness was lower and throughput worse for the global allocator in the reported comparison. The historical equal-wall-clock comparison measured allocator-call compute, not full end-to-end latency.
- P9 E4/H4 did not establish PROBE superiority over ACT/IDS or satisfy the registered exact-DP criterion. Arena-N normalized reward intervals included zero. B8 is an approximate BAMCP-style implementation, not an independently validated canonical BAMCP baseline.
- P9 E5/H5 failed: held-out Spearman correlation between CRR and quality-qualified savings was \(-0.250\), 95% CI \([-0.439,-0.046]\), against the registered threshold of at least \(+0.60\).
- P9 E6 found that exponential forgetting with \(\lambda=0.90\) improved cumulative normalized regret relative to no forgetting in all four registered synthetic shift regimes after Holm correction. BOCPD alarm threshold was not crossed (0/40 per regime). Interpret this as bounded evidence in the specified synthetic regimes, not general non-stationary robustness.
- P9 E7 did not show the registered monotonic improvement in regret with increasing posterior sample count.
- Track A identified that one-step posterior-predictive action values can be calculated directly from the posterior, making rollout estimation unnecessary for that one-step choice. This does not replace general multi-step planning.
- Current Track B state, per `TrackB/STATE.md` and the latest gate specification, is Stage 1 implementation in progress; G1–G6 are not certified passed and no confirmatory outcomes are available. Do not put Track B as a completed empirical contribution unless new saved outputs supersede this state.

**Before publication:** re-open the raw P9 outputs and compute every displayed value, denominator, sample count, interval, and p-value directly. This list is a navigation summary, not a replacement for the raw analysis.

#### 7.2 Mandatory results tables

**Table 1. Testbed and task characteristics**

| Testbed | Horizon | State variables | Action set | Latent uncertainty | Exact oracle | Number of instances |
|---|---:|---|---|---|---|---:|
| T1 | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| Arena-N | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| Arena-Deep | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |

**Table 2. Primary hypothesis outcomes**

| Hypothesis | Estimand | Comparator | Registered margin | Estimate | 95% CI | Adjusted p-value | Decision |
|---|---|---|---:|---:|---|---:|---|
| H1 | EVPI estimator error | Exact oracle | 0.01 tolerance | `[populate]` | `[ ]` | `[ ]` | Failed |
| H2 | THINK regret difference | 512-sim reference | 0.02 NI margin | +0.03238 | [0.01035, 0.05532] | `[verify]` | Failed |
| H3 | Aggregate normalized regret | Equal split | `[registered]` | `[raw result]` | `[ ]` | `[ ]` | Failed |
| H4 | PROBE performance | ACT/IDS/exact DP | `[registered]` | `[raw result]` | `[ ]` | `[ ]` | Failed |
| H5 | CRR predictive association | Held-out quality-qualified savings | rho >= 0.60 | -0.250 | [-0.439, -0.046] | `[verify]` | Failed |
| E6 | Shift-regime cumulative regret | No forgetting | `[registered]` | `[raw result]` | `[ ]` | `[ ]` | Positive bounded result |
| E7 | M sensitivity | Monotonic trend | `[registered]` | `[raw result]` | `[ ]` | `[ ]` | Not supported |

**Table 3. Compute-quality trade-off**

| Method | Simulations/decision | Mean normalized regret | Difference vs reference | CI | Deadline misses | Full wall-clock |
|---|---:|---:|---:|---|---:|---:|
| THINK | 11.76 | 0.16892 | +0.03238 | [0.01035, 0.05532] | `[ ]` | `[ ]` |
| High-compute reference | 48 | 0.13654 | Reference | — | `[ ]` | `[ ]` |

**Table 4. Allocator comparison**

| Allocator | Agent count N | Total compute budget | Aggregate regret | Fairness | Throughput | Full end-to-end latency |
|---|---:|---:|---:|---:|---:|---:|
| Global heap | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| Equal split | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| Entropy proportional | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| Round robin | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |

**Table 5. Track B gate outcomes — do not populate until gates have actually run**

| Gate | Question | Frozen criterion | Result | CI / uncertainty | Status | Artifact/hash |
|---|---|---|---|---|---|---|
| G1 | Multi-step planner necessity | Gate spec v3 | `[pending]` | `[pending]` | Not run / pending | `[ ]` |
| G2 | Estimator calibration | Tolerance selected from development curves before gate | `[pending]` | `[pending]` | Not run / pending | `[ ]` |
| G3 | Allocator headroom | 0.01 normalized regret headroom | `[pending]` | `[pending]` | Not run / pending | `[ ]` |
| G4 | Baseline fidelity/tuning parity | All included baselines audited | `[pending]` | `[pending]` | Not run / pending | `[ ]` |
| G5 | Power/runtime feasibility | >=0.80 power and compute feasibility | `[pending]` | `[pending]` | Not run / pending | `[ ]` |
| G6 | Preregistration/freeze integrity | Hash-bound, disjoint seeds | `[pending]` | `[pending]` | Not run / pending | `[ ]` |

### 8. Discussion

Organize the Discussion around the questions, not around the order of code implementation.

1. **What the evidence says:** the decomposition is useful as a conceptual and analytical separation only under stated assumptions; the registered compute policies did not meet their primary performance claims in P9.
2. **Why THINK failed:** discuss the quality-compute trade-off and what the result implies about the stopping estimator, calibration, and reference comparison. Avoid post-hoc causal claims unless directly tested.
3. **Why allocation failed:** discuss equal-split performance, fairness, throughput, the historical wall-clock measurement limitation, and whether the priority index misestimated marginal benefit.
4. **Why PROBE/CRR claims failed:** discuss calibration, one-step exactness, the direction of H5, denominator instability, and the difference between information value and compute value.
5. **What forgetting contributes:** interpret the bounded synthetic shift result and the BOCPD non-detection carefully.
6. **What Track A changed:** explain the narrowed claim set and corrected estimator interpretation.
7. **What Track B can resolve:** describe its stateful multi-step question as future work until the gates are completed.
8. **Implications:** explain what a practitioner should and should not infer from the findings.
9. **Generalization:** specify which findings are tied to synthetic testbeds, chosen priors, reward structures, horizons, and computational budgets.

### 9. Limitations and threats to validity

Include a dedicated section. At minimum, address:

- **Construct validity:** whether EVPI, computational regret, CRR, and normalized regret measure the intended concepts in every testbed.
- **Internal validity:** random stream independence, hidden-parameter leakage, simulator bugs, policy implementation parity, tuning leakage, seed reuse, and nested data.
- **Statistical conclusion validity:** estimator noise, limited independent seed roots, bootstrap assumptions, multiple testing, power, and interval width.
- **External validity:** synthetic opponents, finite action spaces, chosen priors, horizon, reward model, no real-world deployment, and no external replication.
- **Baseline validity:** incomplete matched implementation of canonical BMPS, dynamic VOC, IDS, and BAMCP; proxy baselines must be named accurately.
- **Runtime validity:** allocator-call timing is not full end-to-end latency; report hardware and workload.
- **Decomposition validity:** simple additive decomposition does not automatically hold for posterior-sampled action selection dependent on the sampled latent parameter.
- **Estimator validity:** finite-sample EVPI error, split-sample bias, reference-planner error, and non-monotonic Monte Carlo outcomes.
- **Research-process validity:** AI-assisted review is not independent expert review; no claims of external validation until performed.
- **Publication completeness:** missing author declarations, venue format, verified final references, and rights/permissions.

### 10. Conclusion

The conclusion should:
- answer each RQ briefly;
- state the strongest supported contribution;
- state the primary failed hypotheses without euphemism;
- state the bounded forgetting result;
- state the current Track B status accurately;
- avoid future work being phrased as an achieved result.

Suggested conclusion draft:

> This study examined whether decision loss under Bayesian uncertainty can be separated into information-limited and computation-limited components and used to guide computation, information gathering, and shared resource allocation. The formal quantities provide a useful vocabulary for distinguishing these sources of loss, but their additive interpretation depends on explicit assumptions about the policy and latent-parameter dependence. In the registered P0–P11 evaluation, the primary hypotheses for estimator tolerance, THINK non-inferiority, shared-budget allocation, PROBE performance, and CRR's predictive direction were not supported. Exponential forgetting improved performance in the four specified synthetic shift regimes, a result that should not be generalized beyond those conditions. The Track A audit further narrowed the one-step and estimator claims. Track B is designed to test stateful multi-step planning and allocation under a more demanding model; until its gates are completed, it remains a proposed follow-on evaluation rather than evidence of validated multi-step superiority. The central lesson is that separating information and computation is not sufficient by itself: estimators, baselines, stopping rules, and allocation indices must each be calibrated and tested against matched references.

### 11. References

Use the target venue's required style (IEEE, ACM, APA, Springer, etc.). Every in-text citation must have a corresponding verified reference entry, and every reference entry must be cited in the manuscript unless the venue permits otherwise.

**Reference verification fields:**
- full author list as required by venue;
- exact title;
- publication venue;
- volume/issue/pages or article number;
- year;
- DOI or stable publisher/arXiv URL;
- version consulted;
- whether primary source was read;
- which claim in the paper it supports.

The reference list reproduced in the project plan is a research starting point, not a submission-ready bibliography. Verify all bibliographic details and read the primary sources before citing. Do not use citations from a generated literature summary without checking the actual papers.

### 12. Acknowledgements and declarations

Add only statements that are true and approved.

- **Funding:** `[Funding body and grant number / “This research received no specific grant...” only if confirmed]`
- **Acknowledgements:** `[People or organizations who consent to acknowledgement]`
- **Conflict of interest:** `[Venue-required declaration; obtain all authors' confirmations]`
- **Data availability:** `[Public repository URL / controlled access / synthetic data release plan]`
- **Code availability:** `[Repository URL, release version, commit hash, license]`
- **Author contributions:** `[Use venue taxonomy such as CRediT; obtain agreement from all authors]`
- **Ethics approval:** `[State whether human/animal participants were involved; obtain institutional determination if required. Do not assert “not applicable” without checking venue and institution requirements.]`
- **Consent:** `[If applicable]`
- **Competing interests:** `[All authors confirm]`
- **Generative AI disclosure:** `[Follow the target venue's policy. State the actual role of AI tools, human verification, and author responsibility. Do not conceal AI use or claim AI is an author unless the venue explicitly permits it.]`
- **Prior dissemination:** `[Preprint, poster, thesis, workshop, conference abstract, or none; verify]`
- **Permissions:** `[Third-party datasets, figures, code, and logos]`

## 13. Figure plan

Create figures from the saved experimental outputs and the actual algorithms. Do not use illustrative numbers as empirical plots.

1. **Figure 1 — Conceptual decomposition:** information-limited versus computation-limited regret, with assumptions annotated.
2. **Figure 2 — AETHER/TRIAGE architecture:** posterior state, THINK, PROBE, ACT, compute budget, deadlines, and allocator.
3. **Figure 3 — Testbed schematic:** T1, Arena-N, and final Arena-Deep state transitions.
4. **Figure 4 — Estimator calibration:** bias/RMSE versus simulation count \(M\), with uncertainty bands and exact-oracle line.
5. **Figure 5 — THINK Pareto curve:** normalized regret versus simulations and full wall-clock time.
6. **Figure 6 — Allocator performance:** aggregate regret versus agent count/heterogeneity under equal total budgets.
7. **Figure 7 — Fairness-throughput-quality trade-off:** report all axes and definitions.
8. **Figure 8 — PROBE/ACT comparison:** expected return/regret and information acquisition cost.
9. **Figure 9 — CRR diagnostic:** held-out CRR versus quality-qualified compute savings; include failed registered direction, not only exploratory alternatives.
10. **Figure 10 — Forgetting and shift recovery:** performance over time for each registered shift regime.
11. **Figure 11 — Track B planner necessity:** only after G1 passes/fails with the frozen evaluation.
12. **Figure 12 — Track B estimator calibration and allocator headroom:** only after G2/G3 are complete.

For each figure, record data file, script, commit, seed roots, statistical interval, and caption. Include units and sample sizes in captions.

## 14. Supplementary material / appendices

The following should be prepared as a supplement or appendix depending on the venue's page limit:

- A. Full notation and assumptions.
- B. Complete proofs and counterexamples.
- C. Full pseudocode and computational complexity.
- D. Testbed specifications and state/action/transition tables.
- E. Baseline implementation/fidelity audit.
- F. Hyperparameter search spaces and tuning logs.
- G. Preregistration, amendments, and gate specifications.
- H. Seed-generation method and seed disjointness evidence (do not publish private secrets; seeds themselves may be included if safe and required).
- I. Full statistical analysis plan and multiple-comparison correction.
- J. Full results tables, including null/negative findings.
- K. Ablations and sensitivity analyses.
- L. Runtime/hardware benchmarks.
- M. Software environment, dependency lock, source hashes, and reproduction commands.
- N. Additional plots and failure cases.
- O. AI-use disclosure and human review record if required by venue.

## 15. Reproducibility and artifact-release checklist

- [ ] Freeze the final paper's source commit.
- [ ] Freeze the final experiment configurations.
- [ ] Verify all source/data/result hashes.
- [ ] Verify P0–P11 and Track A archive integrity.
- [ ] Verify Track B archive integrity after all runs.
- [ ] Confirm no confirmatory seed was used for tuning, debugging, or exploratory inspection.
- [ ] Provide a clean environment installation procedure.
- [ ] Provide one command per experiment or a single documented reproduction entry point.
- [ ] Provide analysis scripts that regenerate all tables and figures.
- [ ] Include raw machine-readable outputs where permitted.
- [ ] Include logs for failed runs and exclusions.
- [ ] Document expected runtime and hardware.
- [ ] Test reproduction from a clean checkout.
- [ ] Tag a release and archive it with a DOI if possible.
- [ ] Check the license and permissions for all included assets.

## 16. Venue selection and submission preparation

Do not select a venue based only on prestige or a vague “international conference” label. Compare candidate venues using:
- topic fit (AI planning, decision theory, metareasoning, multi-agent systems, applied AI);
- full-paper versus short-paper format;
- page limits and supplement policy;
- review model and reproducibility requirements;
- publication indexing and proceedings publisher;
- deadlines and notification dates;
- travel/registration costs and student support;
- open-access fees and waiver options;
- rules on prior preprints and AI-assisted writing;
- whether the paper's actual contribution level fits the venue.

Before submission:
- [ ] Download the current official template.
- [ ] Match section headings, citation style, figure resolution, and page limit.
- [ ] Run spelling/grammar and reference checks.
- [ ] Ensure all authors approve the final PDF.
- [ ] Check plagiarism/similarity and reuse of text from prior reports/manuscripts.
- [ ] Confirm no duplicate/concurrent submission.
- [ ] Confirm author identities, affiliations, and metadata.
- [ ] Confirm ethics, funding, conflict, data/code, and AI declarations.
- [ ] Check that the abstract and conclusion match the actual final results.
- [ ] Check every number in the abstract against the Results section.
- [ ] Check every claim against the evidence ledger.
- [ ] Obtain a human expert's final technical review.

## 17. Claim-to-evidence matrix for the integrated paper

| Candidate claim | Evidence required | Current status | Safe wording now |
|---|---|---|---|
| AETHER distinguishes information- and computation-related loss | Formal definitions and valid decomposition proof | Partially supported; assumptions matter | “We define and study…” |
| Additive decomposition is universally valid | Proof covering all action-selection dependencies | Not supported | Do not claim |
| CRR predicts compute savings | Held-out predictive validation | P9 H5 failed | “The registered predictive hypothesis was not supported.” |
| THINK reduces compute without unacceptable quality loss | Non-inferiority under matched budget/reference | P9 H2 failed | “THINK reduced simulations but failed the registered non-inferiority criterion.” |
| Global allocator beats equal split | Paired equal-budget aggregate regret and fairness/latency | P9 H3 failed | “No superiority was established; equal split performed better at several tested N.” |
| PROBE beats ACT/IDS | Fidelity-audited matched baselines and registered test | P9 H4 failed | “The registered PROBE superiority claim was not supported.” |
| Forgetting improves shift adaptation | Replicated, corrected comparisons in registered regimes | Bounded positive E6 | “In four specified synthetic regimes…” |
| One-step rollout is unnecessary for posterior-predictive greedy choice | Exact posterior expectation calculation | Supported in audited one-step setting | “For the audited one-step setting…” |
| Multi-step posterior-sampled planning is superior | Track B G1, matched baselines, exact oracle where feasible | Pending | Do not claim |
| Track B estimator is calibrated | G2 with frozen tolerances and independent validation | Pending | Do not claim |
| Track B allocator has practical headroom | G3 oracle-headroom test and subsequent estimated-policy test | Pending | Do not claim |
| AETHER generalizes to real systems | External replication/deployment | Not established | Do not claim |

## 18. Final manuscript assembly checklist

### Scientific content
- [ ] One precise research question and scope.
- [ ] Formal definitions with consistent notation.
- [ ] Proposition assumptions and proof checked by a human expert.
- [ ] Related work updated through submission date.
- [ ] Baselines correctly named and fidelity-audited.
- [ ] Experimental protocol reproducible.
- [ ] Primary and exploratory results separated.
- [ ] Failed hypotheses reported.
- [ ] Confidence intervals, sample sizes, and effect sizes included.
- [ ] Limitations and threats to validity explicit.
- [ ] Conclusion does not overstate the evidence.

### Editorial and submission content
- [ ] Title, abstract, keywords.
- [ ] Authors, affiliations, corresponding author.
- [ ] Venue template and formatting.
- [ ] Figures, tables, captions, and references.
- [ ] Acknowledgements and funding.
- [ ] Author contributions.
- [ ] Conflicts of interest.
- [ ] Ethics/consent statement where applicable.
- [ ] Data/code availability.
- [ ] AI-use disclosure according to venue policy.
- [ ] Permissions and licensing.
- [ ] Supplementary material.
- [ ] Final author approval and submission metadata.

### AETHER-specific closeout
- [ ] Reconcile this dossier with the newest Track B `STATE.md`, gate specification, logs, and result files.
- [ ] Do not rely on a stale status snapshot after additional Track B work.
- [ ] Recompute P9 summary numbers from raw outputs.
- [ ] Replace provisional Track B statements only when actual gate outputs exist.
- [ ] Have an independent human expert audit the mathematics and experimental design.
- [ ] Conduct the final novelty/related-work review.
- [ ] Freeze the paper and artifact release together.

---

# PART III — MANUSCRIPT DRAFT SCAFFOLD

This is the clean paper-facing outline to copy into the target venue template. It is intentionally a scaffold with clearly marked author/result fields; the project dossier above supplies the technical background and evidence history.

## Title

AETHER: Decomposing Decision Regret into Information and Computation Costs for Adaptive Planning under Shared Budgets

## Abstract

[Use the provisional abstract in Section 11.1, then revise after all included experiments are final.]

## Keywords

Bayesian decision-making; value of information; rational metareasoning; computational regret; Bayesian adaptive planning; adaptive computation; information gathering; multi-agent resource allocation.

## 1. Introduction

[Write from Section 12, Introduction. Include the problem, gap, RQs, evidence-based contributions, and paper roadmap.]

## 2. Related Work

[Write from Section 12, Related work. Add verified primary-source citations and the comparison table.]

## 3. Problem Formulation

[Define latent variables, history, posterior, actions, rewards, horizon, computation budget, probe cost, and stochasticity.]

## 4. Regret Decomposition and AETHER

[State EVPI, computational regret, assumptions, proposition, proof, counterexample, CRR, and exact scope.]

## 5. TRIAGE Algorithms

[Describe THINK, PROBE, ACT, shared allocator, and forgetting only to the extent implemented and evaluated. Add numbered pseudocode.]

## 6. Experimental Methodology

[Describe T1, Arena-N, final Track B testbed if eligible; baselines, metrics, tuning, seeds, runtime, preregistration, and statistics.]

## 7. Results

[Populate from saved raw results. Include all registered outcomes, including failed hypotheses and null results. Add Track B only if gates have run.]

## 8. Discussion

[Interpret results, compare to prior work, explain failures and bounded positive findings, discuss implications.]

## 9. Limitations and Threats to Validity

[Use Section 12.9 and add any new limitations revealed by Track B.]

## 10. Conclusion

[Use the conclusion draft in Section 12.10, updated to the final Track B status.]

## Declarations

Funding: `[ ]`

Conflicts of interest: `[ ]`

Author contributions: `[ ]`

Data availability: `[ ]`

Code availability: `[ ]`

Ethics approval/consent: `[ ]`

Generative AI use: `[ ]`

Acknowledgements: `[ ]`

## References

[Verified venue-formatted references only.]

## Supplementary Material

[Proofs, algorithms, testbed specification, preregistration, seed manifest, raw tables, additional figures, environment lock, and reproduction instructions.]

---

# PART IV — EDITORIAL RULES FOR THIS PROJECT

1. **No invented results.** A missing result remains a placeholder or is reported as not run.
2. **No laundering failed hypotheses.** P9 H1–H5 outcomes remain visible even if the paper's narrative changes.
3. **No false completion of Track B.** Track B methods may be described as a planned/ongoing study; empirical claims require saved, auditable gate outputs.
4. **No overclaiming novelty.** Similarity to existing metareasoning, VOC, IDS, BAMCP, and multi-agent allocation work must be evaluated from primary sources.
5. **No misleading algorithm names.** Approximate BAMCP-style or posterior-sampled planners must not be called canonical BAMCP unless fidelity is demonstrated.
6. **No selective runtime.** Report full end-to-end wall-clock, hardware, workload, and the historical allocator-call-only timing caveat.
7. **No hidden post-hoc changes.** Distinguish registered hypotheses, amendments, exploratory analyses, and redesigns.
8. **No unsupported authorship/declaration claims.** All author metadata and disclosures require author confirmation.
9. **No unverified references.** Bibliographic metadata and claims must be checked against primary sources.
10. **No submission before human review.** Mathematical proof, experimental design, literature positioning, and venue compliance require review by qualified human coauthors/advisors.


---

# Authoritative Track B status update — 30 November 2026 (supersedes earlier pending snapshots)

This addendum supersedes earlier statements in this dossier that G1–G6 were unrun or wholly pending. Historical appendices above are retained as historical source reproductions and are not silently rewritten.

| Gate | Current outcome | Scope / caveat |
|---|---|---|
| G1 | **NOT PASSED; closed no-go for current testbed/method** | Posterior-sampled planner did not meet the registered advantage over tuned expectimax; exact small instances are already solved by shallow expectimax. |
| G2 | **PASSED, narrowly scoped** | Exact-small-instance estimator calibration for V_BA, V_PI, EVPI and B1-relative R_comp only. |
| G3 | **PASSED, development oracle headroom only** | Privileged latent-world oracle beat equal split by 0.014686 normalized return; this does not validate a learned allocator. |
| G4 | **NOT PASSED overall** | Restricted core parity audit exists; BMPS, dynamic VOC, canonical IDS and independent BAMCP remain excluded. |
| G5 | **NOT PASSED** | Power for TB-H2/H3/H4 is not estimable; full end-to-end workload and available compute budget are not established. |
| G6 | **BLOCKED; no freeze** | Development-root integrity prechecks pass, but no confirmatory manifest or roots were created because G1/G4/G5 and human-review prerequisites remain unresolved. |

**Current integrated decision:** Track B is not eligible for confirmatory execution. No confirmatory seeds have been generated or consumed. P0–P11 and Track A remain read-only. The machine-readable and detailed reports are in `TrackB/docs/G1_G6_integrated_gate_status.md`, `TrackB/docs/G5_runtime_power_assessment_v1.md`, `TrackB/docs/G6_integrity_precheck_v2.md`, and `TrackB/prereg/g6_integrity_precheck_v2.json`. The Track B preregistration remains a draft, not a freeze artifact.


# Authoritative Track B status update v2 — 30 November 2026 (supersedes prior gate matrix)

This update supersedes the previous Track B gate matrix immediately above. That earlier matrix is retained as a historical snapshot; it is not the current status.

| Gate | Current outcome | Scope / caveat |
|---|---|---|
| G1 | **NOT PASSED; closed no-go for current testbed/method** | Posterior-sampled planner did not meet the registered advantage over tuned expectimax. |
| G2 | **PASSED, narrowly scoped** | Exact-small-instance estimator calibration and B1-relative R_comp only. |
| G3 | **PASSED, development oracle headroom only** | Privileged latent-world oracle beat equal split by 0.014686 normalized return; it does not validate a learned allocator. |
| G4 | **PASSED WITH FORMAL SCOPE REDUCTION** | Included set: B1, depth-d expectimax, fixed-budget posterior-sampled rollout M={8,16,32}, and equal split. BMPS, dynamic VOC, canonical IDS and independent BAMCP are explicitly dropped/disclosed under the master plan's fix-or-drop provision. This is not full literature-baseline parity. |
| G5 | **NOT PASSED** | H2/H3/H4 power remains unavailable; the prior-only static allocation optimizer over the 64 G3 roots selects equal split, while the G3 oracle uses unavailable latent-theta information. Equal-end-to-end-time data and a total compute ceiling are absent. |
| G6 | **TECHNICAL PREFLIGHT CLEARED; FINAL FREEZE BLOCKED** | 160 development roots pass provenance checks; one-shot chunk-ledger and manifest-validation code is implemented/tested. No confirmatory manifest or roots have been created. |

## G4 scope amendment

The master plan allows baselines that cannot be implemented faithfully to be dropped and disclosed rather than represented by weak proxies. The restricted G4 audit used 16 shared tuning roots and 16 separate held-out roots, three candidate settings for each tunable method, a common metric, and a 120-second per-method tuning cap. Selected settings were expectimax depth 3 and posterior rollout M=32. Held-out means were B1 0.404130, expectimax 0.409257, and posterior rollout 0.398484. The rollout planner did not outperform expectimax. G4 is therefore a restricted parity pass only, not a performance or novelty result.

The excluded methods have different native algorithmic substrates: BMPS learns a metalevel policy for selecting computations; dynamic VOC computes future computation values within MCTS; canonical IDS selects online actions by a regret/information ratio; BAMCP is Bayes-adaptive Monte-Carlo tree search with root sampling and backups. The current implementations do not reproduce those algorithms, so none is mislabeled as such. Primary sources: [BMPS](https://www.auai.org/uai2018/proceedings/papers/269.pdf), [dynamic VOC](https://proceedings.mlr.press/v124/sezener20a.html), [IDS](https://pubsonline.informs.org/doi/10.1287/opre.2017.1663), and [BAMCP](https://www.gatsby.ucl.ac.uk/~dayan/papers/guez_jair2013.pdf).

## G5 reanalysis

The 64-root G3 data were re-aggregated into six agent-specific prior-predictive normalized-return curves at M={8,16,32}. All 76 feasible allocations with total budget 96 were enumerated. The best fixed prior-only allocation was exactly (16,16,16,16,16,16), with mean macro normalized return 0.45500694, equal to equal split. This is a descriptive calculation on development data, not a held-out test. It shows that the G3 oracle's benefit relies on latent-world information unavailable to a prior-only static allocator. A posterior-conditioned dynamic allocator may differ, but it has not been implemented or evaluated.

G5 remains not passed because the adaptive stopping rule is not frozen, the learned allocator has no paired development outcomes, the equal-time comparison is missing, and no full-runner compute ceiling/reserve-root calculation exists. A linear extrapolation of the G3 diagnostic runtime is not accepted as a workload certificate.

## G6 readiness

The existing 160-root development registry has unique IDs/seeds, and the retained P8/P9 screening reports zero overlap with the explicitly recorded legacy/confirmatory roots. The added `freeze_guard.py` validates future frozen manifests for uniqueness/disjointness and atomically prevents chunk/root replay. Four new unit tests use synthetic dummy roots; a development-only dry run confirms all 160 retained roots are already marked used and no confirmatory manifest exists. A pre-freeze candidate hash snapshot covers 26 protocol/code/test/environment/evidence inputs.

G6 is unblocked for freeze preparation, but final G6 is not passed: there is no final approved primary hypothesis set, sample-size/reserve block, CRN policy, end-to-end runner budget, independent human review, confirmatory manifest, or freeze tag. No confirmatory roots were generated, printed, or consumed.

## Validation and deliverables

The full Track B-local test suite passes: **56 passed**. The one-shot guard tests are included. Original P0–P11 and Track A sources remain read-only. Detailed reports: `TrackB/docs/G4_closeout_v3.md`, `TrackB/docs/G5_reassessment_v2.md`, `TrackB/docs/G6_unblock_preflight_v3.md`, and `TrackB/docs/G1_G6_integrated_gate_status_v2.md`. The preregistration remains a draft, not frozen.


# Authoritative Track B status update v3 — 30 November 2026 (current synchronized gate matrix)

This update supersedes v1/v2 gate matrices above. Earlier snapshots remain historical evidence and are not rewritten.

| Gate | Current outcome | Scope / caveat |
|---|---|---|
| G1 | **NOT PASSED; closed no-go for current testbed/method** | Posterior-sampled planner failed against tuned expectimax; exact-small instances show shallow expectimax can match Bayes-adaptive DP. |
| G2 | **PASSED, narrowly scoped** | Registered exact-small-instance estimator calibration and B1-relative R_comp only. |
| G3 | **PASSED, development oracle diagnostic only** | Privileged latent-theta oracle beat equal split by 0.014686 normalized return (95% root-cluster CI [0.012549, 0.016846]); no deployable allocator claim. |
| G4 | **PASSED WITH FORMAL SCOPE REDUCTION** | B1, depth-d expectimax, fixed-budget posterior-sampled rollout M={8,16,32}, and equal split; oracle diagnostic only. BMPS, dynamic VOC, canonical IDS and independent BAMCP dropped and disclosed. |
| G5 | **NOT PASSED — complete v3 assessment** | Available contrasts have planning diagnostics; adaptive stopping, deployable allocator, equal-end-to-end-time primary comparisons remain not estimable. Full runner and owner-supplied compute ceiling absent. |
| G6 | **TECHNICAL PREFLIGHT CLEARED; FINAL FREEZE BLOCKED** | Development provenance and one-shot chunk controls preflight pass; final preregistration freeze awaits G5 and independent human review. |

## Complete G5 v3 result

G5 v3 consolidates all available G1/G3/G4 paired-root evidence using one-sided Bonferroni alpha 0.05/3 and 80% target-power planning. These are normal-approximation diagnostics, not final simulation/bootstrap power certification:

- G1 posterior rollout vs expectimax: 32 independent root clusters, mean paired effect -0.006808, cluster SD 0.048466; approximate N=52 for a true +0.02 effect. This does not authorize reopening G1.
- G3 privileged oracle vs equal split: 64 roots, mean +0.014686, SD 0.008785; approximate N=7 for +0.01, but the variance is invalid for a deployable allocator because the oracle sees latent theta.
- G4 expectimax vs B1: 16 held-out roots, mean +0.005127, SD 0.012065. Posterior rollout vs expectimax: mean -0.010773, SD 0.014417. These are restricted tuning-audit diagnostics, not confirmatory hypotheses.
- TB-H2 stopping, TB-H3 posterior-conditioned allocator, and TB-H4 equal-end-to-end-time remain not estimable because the methods and paired held-out outcomes do not exist.

The prior-only static allocation audit over six agents, 64 G3 roots, and budgets {8,16,32} selects equal split (16 each), with score 0.45500694 and zero gain. G3's oracle advantage requires privileged latent-world information unavailable to the deployable allocator.

Runtime inventory: G3 six-agent exact-conditional oracle job 27.884 s/64 roots (0.435688 s/root); G4 tuning audit 1.155 s; single-agent planner microbenchmark 1.000 ms median and 2.069 ms p95; PSRL sampled-model DP 3.451 s for 2,502,720 model transitions; synthetic 1,100-row checkpoint median write 0.873 ms and SHA-256 0.138 ms. Linear G3 extrapolation for 1,100 roots including 10% reserve is 479.256 s, explicitly not a full-runner certificate. No project-owner compute ceiling or final integrated runner has been supplied.

**G5 remains NOT PASSED.** No threshold was relaxed, no confirmatory roots generated, and no confirmatory data accessed. A future pass requires a separately versioned testbed/method redesign, validated stopping and dynamic allocator, fresh development outcomes, simulation/bootstrap power for every active primary, a full-runner benchmark, and a declared compute budget.

## Current source-of-truth files and validation

The canonical integrated matrix is `TrackB/docs/G1_G6_integrated_gate_status_v3.md`; G5 report is `TrackB/docs/G5_complete_closeout_v3.md`; machine-readable G5 evidence is `TrackB/results/trackB/dev/g5_complete_v3.json`. Reproduction: `python scripts/run_g5_complete_v3.py` from TrackB. TrackB-local tests: **59 passed**. Python compilation passed. P0–P11 and Track A remain read-only. The preregistration is still a draft; no confirmatory manifest, freeze tag or confirmatory roots exist.


# Authoritative Track B v4 redesign update — 30 November 2026 (G1–G6 development/freeze gates cleared)

This is a **new, independent Track B v4 redesign**. It supersedes earlier Track B gate matrices for the current v4 development/freeze status, but it does not rewrite or erase v1–v3 results. The earlier G1 no-go on Arena-Deep v3 remains historical evidence about that earlier testbed/method. P0–P11 and Track A source material remain unchanged and read-only.

## v4 gate status

| Gate | Outcome | Evidence boundary |
|---|---|---|
| G1 | **PASS** | Three-query exact metalevel planner clears B1 and depth-2 by the frozen 0.02 margin on the complementary-diagnostic synthetic task. Not a general deep-search claim. |
| G2 | **PASS** | Exact two-diagnostic parity-instance calibration; B1-relative computational regret only. |
| G3 | **PASS** | Latent-quality oracle headroom over equal split; an upper-bound diagnostic, not a deployable allocator. |
| G4 | **PASS — restricted scope** | B1, depth-d expectimax, fixed prior, equal split, posterior-conditioned dynamic allocator and oracle. BMPS, dynamic VOC, canonical IDS and independent BAMCP remain explicitly excluded; no proxy is named as one of those algorithms. |
| G5 | **PASS** | H2 adaptive stopping, H3 equal-query dynamic allocation, H4 equal-wall-clock allocation, planning power, and end-to-end feasibility for the specified synthetic workload. |
| G6 | **PASS — preregistration freeze only** | Frozen preregistration, 395-root confirmatory seed plan, one-shot ledger, seed-disjointness audit, development-only dry run, and SHA-256 package freeze. No confirmatory roots consumed and no confirmatory outcomes collected. |

## v4 computational environment

Each independent project has latent quality Z∈{high,low} with prior 0.5 and two fair latent diagnostic bits. A screen is positive with probability 0.95 for high-quality and 0.05 for low-quality. Two diagnostic queries are gated behind the screen; their binary symmetric channel accuracies are 0.99 for high-quality and 0.51 for low-quality. The terminal action predicts the XOR/parity of the two latent bits. Until both diagnostics are observed, the unobserved fair bit keeps terminal accuracy at 0.5. Completing the three-step chain yields exact prior expected accuracy 0.7402. This is an intentionally complementary-information stress test, not an external benchmark or claim about real-world tasks generally.

For the shared-budget setting, four projects have stakes (1.0,1.1,0.9,1.2); a total budget of ten queries screens all projects and leaves six diagnostic queries. Equal split completes two projects; the public-observation-only dynamic allocator completes the three highest posterior/prior blend scores using the G4-tuned signal blend 0.5. The oracle sees latent quality and is used only as a privileged upper-bound diagnostic.

## v4 results

### G1 — multi-step computation necessity

256 independent development roots. Candidate full-horizon expected accuracy is 0.7402; B1 and depth-2 value are 0.5. Mean candidate advantage is +0.23645 over each comparator, with paired 95% root-bootstrap intervals [0.20645,0.26645]. Both lower bounds exceed zero and both effects exceed the frozen 0.02 margin. The design deliberately exposes the complementary-value gap; no general deep-search superiority claim is made.

### G2 — estimator calibration

100 independent Monte Carlo replications × 2,048 episodes. Exact targets: V_BA=0.7402, V_PI=1.0, EVPI=0.2598, B1=0.5, R_comp(B1)=0.2402, R_total(B1)=0.5. RMSE / bootstrap upper 95% bound: V_BA 0.01046/0.01155; EVPI 0.01046/0.01151; R_comp 0.01442/0.01594; R_total 0.01034/0.01139. The highest upper bound is below 0.025; decomposition closure error is zero at reported precision. Scope remains exact small instance and B1 reference.

### G3 — oracle headroom

512 independent four-project development roots. Mean oracle-minus-equal-split macro-normalized return is +0.110076; paired 95% root-bootstrap interval [0.103045,0.117040], exceeding the 0.01 headroom margin. This is not evidence of deployable oracle access.

### G4 — comparator fidelity/tuning parity

16 tuning roots and 16 separate held-out roots. Selected expectimax depth is 3 and allocator signal blend is 0.5. Held-out normalized returns: B1 0.50000; depth-2 0.50000; depth-3 0.71020; dynamic allocator 0.71444; equal split 0.62867; fixed-prior allocation 0.66301; oracle 0.71444. G4 is a restricted fidelity/tuning protocol pass, not a superiority claim. Excluded methods remain BMPS, dynamic VOC, canonical IDS and independent BAMCP.

### G5 — power/runtime feasibility

**H2 adaptive stopping:** Exact expected net utility is 0.6681 for adaptive stopping versus 0.6502 for the best fixed budget of three queries (exact net advantage +0.0179); expected compute is 2 versus 3 queries. On 256 development roots, mean net-utility difference is +0.016068 with paired 95% interval [0.005291,0.025664]; observed adaptive query count 1.96094 versus 3 fixed. H2 passes its 0.02 non-inferiority margin and fewer-compute requirement.

**H3 dynamic allocation at equal compute:** 256 paired four-project roots; both controllers use ten query units. Dynamic minus equal-split mean normalized return is +0.111304, paired 95% interval [0.101884,0.120813], exceeding the 0.01 superiority margin.

**H4 equal-wall-clock:** 5,000 timed episodes per controller. Timing includes root creation, public-observation controller/allocator, all allocated noisy diagnostic transitions, terminal parity action, and scoring. Dynamic p95 is 0.042033 ms; equal-split p95 is 0.040511 ms, both under the frozen 10 ms cap. H4 uses the H3 analytically integrated expected-return estimand and verifies that the full controller/environment path executes within the cap.

**Power:** Paired-root SDs (not standard errors), one-sided Bonferroni planning alpha 0.05/3 and 80% target power. Required approximate N: G1=11, H2=48, H3=6, H4=6; the frozen plan floors primary N at 64 and adds 7 reserves per root family. G2 has 100 primary replications plus 11 reserve replications. Estimated planning power at N=64 is >0.9999 for G1, 0.9053 for H2, and >0.999 for H3/H4. Projected total single-process package workload is 60 seconds against a declared 600-second cap (estimated core measured work 0.50398 seconds; includes a 10× factor and minimum 60-second cold-start/I/O/analysis allowance). These are planning estimates for this defined synthetic workload, not a hardware guarantee.

## G6 — seed freeze and integrity

A fresh confirmatory seed family was generated after the preregistration and G1–G5 development outcomes were fixed. Allocation: G1 64+7 reserve; G2 100+11; G3 64+7; H2 64+7; H3/H4 paired family 64+7. Total: 356 primary plus 39 reserve = 395 registered roots/replications. The audit scanned 219 legacy Track B JSON files and found 6,522 unique historical seed values; v4 has 1,412 unique development seeds. Confirmatory seeds are unique and have zero overlap with either historical or v4 development seeds. Manifest and one-shot ledger IDs match; the manifest SHA-256 is recorded in the ledger. Every ledger entry remains unused.

The one-shot ledger rejects unknown IDs, incorrect seed fingerprints, repeated consumption and reserve use without a primary retirement. It uses an exclusive lock and atomic JSON replacement. The G6 dry run used development seeds only, left the confirmatory ledger byte-for-byte unchanged, and consumed zero confirmatory roots. The 45-input SHA-256 freeze manifest verifies with zero missing, extra or hash-mismatched files.

## v4 validation and reproduction

- Track B v4 test suite: **16 passed**.
- Python compilation: passed.
- G1–G5 result files each have `pass=true` under their frozen v4 criteria.
- G6 seed audit and dry run pass; confirmatory ledger consumed count remains zero.
- Git freeze tag: `prereg-freeze-trackB-v4`; commit: `4519e5e975873132200d20f94e7ba1f49b57f777`.
- Main project: `AETHER_TrackB_Redesign_v4/`.

## Scope and author-owned requirements

All v4 gates are cleared **within the declared synthetic/testbed and comparator scope**. This does not mean confirmatory hypotheses have passed; confirmatory outcomes do not yet exist. No claim of external validity, production readiness, state-of-the-art performance, or superiority over excluded methods is supported. Independent domain-expert review, author and affiliation details, funding/conflict declarations, institutional AI-use approval, IP/release permissions and target-venue formatting remain author-owned before submission. Further external validation on non-parity or real datasets is required for broader claims.


---

# 10. Track B v4 — final confirmatory execution and publication closeout

This section is an addendum to the historical project dossier. It does not rewrite P0–P11, Track A, or Track B v1–v3. The frozen Track B v4 source package is immutable; confirmatory execution and post-run outputs are held in a separate execution directory.

# AETHER final stages — completion and handoff status

**Date:** 30 November 2026  
**Decision:** Technical research stages completed for Track B v4; submission requires author/institution sign-off.

## Stage-by-stage completion

| Stage | Status | Result |
|---|---|---|
| 1. Independent freeze audit | Complete | 45 hash-bound inputs matched; 16 tests passed; 395 confirmatory ledger entries initially unused. |
| 2. Confirmatory execution | Complete | 356 registered primary roots consumed exactly once; 39 reserves unused; no retirements. |
| 3. Confirmatory statistical analysis | Complete | G1, G2, G3, H2, H3 and H4 criteria all passed under frozen criteria. |
| 4. Robustness and ablation | Complete (exploratory) | Screen-model sensitivity, fixed-prior and pair-complete references, score-weight plateau, stopping-cost sensitivity. All analyses separated from confirmatory claims. |
| 5. Research manuscript | Draft complete | Separate Track A and Track B v4 manuscripts prepared; figures and results tables included. |
| 6. Submission preparation | Partially complete | Submission checklist and release package prepared. Independent human review, author declarations, institutional AI/IP approval, venue selection, final formatting, and submission are pending. |

## Confirmatory conclusions

- G1 passed: full-horizon planner gain +0.22520 over B1/depth-2, 95% paired bootstrap interval [0.16520, 0.28520].
- G2 passed: all RMSE upper 95% bounds below 0.025; maximum decomposition closure error 0.
- G3 passed: latent-quality oracle gain +0.09809 over equal, interval [0.07934, 0.11737]; diagnostic only.
- G4 passed for the restricted comparator scope. It is a tuning/fidelity gate, not proof of superiority; BMPS, dynamic VOC, canonical IDS and independent BAMCP remain excluded.
- H2 passed: adaptive stopping gain +0.02897 over best fixed baseline, interval [0.02149, 0.03644], average 2.03125 queries vs 3.
- H3 passed: dynamic allocator gain +0.11791 over registered equal-share, interval [0.09809, 0.13827].
- H4 passed: same outcome estimand as H3 plus runtime; p95 0.04517 ms dynamic and 0.03269 ms equal, both under 10 ms.
- G6 passed: technical freeze and post-run integrity audit. All 356 primary roots consumed once; 39 reserves unused.

## Essential qualifications

1. All positive Track B v4 findings are specific to the constructed synthetic complementary-parity environment.
2. The registered equal-share method allocates diagnostic units `[2,2,1,1]`; incomplete pairs have no terminal benefit. The fixed-prior exploratory comparison narrows the dynamic-allocation advantage.
3. H4 shares H3's outcome estimand and adds a timing gate; it is not an independent reward replication.
4. The stopping policy cannot skip the pre-screen computation and loses to no computation at exploratory query cost 0.15.
5. Positive score weights {0.25,0.5,0.75,1} selected identical rankings in the corrected paired ablation; 0.5 is not uniquely identified.
6. The earlier Track A primary hypotheses all failed, and Track B v1–v3 G1 failures remain part of the history. None is erased or pooled with v4.
7. No result establishes superiority over the excluded literature algorithms or external/production validity.

## Canonical evidence locations

- Frozen source and preregistration: `AETHER_TrackB_Redesign_v4_G1_G6_Frozen_2026-11-30.zip`
- Confirmatory raw results: `execution/results/G1_checkpoint.json`, `G2_checkpoint.json`, `G3_checkpoint.json`, `G5_H2_checkpoint.json`, `G5_H3_H4_checkpoint.json`
- Confirmatory summary and statistics: `execution/results/confirmatory_summary_v4.json`, `confirmatory_analysis_v4.json`
- Post-run audit: `execution/results/postrun_integrity_audit_v4.json`
- Exploratory evidence: `execution/results/exploratory_robustness_v1.json`, `exploratory_paired_ablation_v3.json`
- Exploratory interpretation: `execution/reports/Exploratory_Robustness_Report_v1.md`
- Manuscripts: `execution/manuscript/TrackA_Manuscript_Draft_v3.md`, `TrackB_v4_Confirmatory_Manuscript_Draft_v1.md`
- Submission checklist: `execution/reports/Submission_Readiness_Checklist.md`

## Final handoff

The technical work is complete enough for a supervisor and independent domain expert to review. The corresponding author should now own the remaining publication actions. Do not alter the frozen source, thresholds, root allocation, confirmatory outputs or decision labels. Any new algorithmic comparator or environment belongs in a new preregistered study version.


# AETHER — final project synthesis and publication roadmap

**Date:** 30 November 2026  
**Scope:** P0–P11 / Track A v3, Track B v1–v3, and the independent Track B v4 confirmatory study.  
**Purpose:** synchronize the research record and decide how the work should be presented for publication.

## 1. Executive summary

AETHER now contains two distinct empirical stories that should not be pooled into one undifferentiated result set.

- **Track A** is a preregistered negative evaluation of the original decomposition-guided THINK/PROBE/ACT and shared-budget framework. All five original primary hypotheses failed. A bounded positive result was observed for exponential forgetting in four synthetic shift regimes. The Track A v3 manuscript is a separate, detailed draft and should remain a separate paper candidate.
- **Track B v1–v3** are historical development attempts. The first stateful testbeds did not establish the required advantage over shallow expectimax; G1 was closed no-go for those versions. Their failures remain documented and are not pooled with v4.
- **Track B v4** is a new preregistered synthetic stress test. Its confirmatory G1, G2, G3, H2, H3 and H4 criteria passed. G4 passed for the explicitly restricted comparator set. G6 passed its technical freeze and post-run integrity audit. The results establish a proof-of-mechanism for the designed complementary-parity task, not external generality.

The strongest publication strategy is **two coordinated manuscripts**, rather than forcing the negative Track A study and the deliberately constructed Track B v4 stress test into one paper with a single contribution claim.

## 2. Canonical gate ledger

| Workstream | Gate / phase | Current decision | Evidence boundary |
|---|---|---|---|
| Track A P0–P11 | E1/H1 estimator validity | Failed | Registered T1 tolerance missed at all M; RMSE 0.01783 at M=64 |
| Track A P0–P11 | E2/H2 THINK non-inferiority | Failed | 0.16892 vs 0.13654 reference regret; paired difference +0.03238 |
| Track A P0–P11 | E3/H3 global allocator | Failed | Equal split better at N=16,64,256; N=4 inconclusive |
| Track A P0–P11 | E4/H4 PROBE | Failed | Did not beat registered alternatives or exact-DP epsilon criterion |
| Track A P0–P11 | E5/H5 CRR predictive index | Failed | Spearman −0.250, 95% CI [−0.439, −0.046], vs registered +0.60 threshold |
| Track A P0–P11 | E6 forgetting | Bounded positive | λ=0.90 improved cumulative regret in all four synthetic shift regimes; BOCPD alarm 0/40 per regime |
| Track A P0–P11 | E7 sample sensitivity | No monotonic effect | Increasing posterior samples did not monotonically improve regret |
| Track B v1–v3 | Earlier G1 | Failed/no-go | Existing testbeds did not create enough multi-step necessity gap; results remain historical |
| Track B v4 | G1 | Pass | Full-horizon planner vs B1/depth-2 +0.22520; 95% CI [0.16520,0.28520] |
| Track B v4 | G2 | Pass, scoped | Four exact small-instance estimator RMSE upper bounds below 0.025 |
| Track B v4 | G3 | Pass, diagnostic | Oracle vs equal +0.09809; latent-quality oracle only |
| Track B v4 | G4 | Pass, restricted | B1, expectimax, fixed prior, equal, dynamic and oracle only; major literature baselines excluded |
| Track B v4 | G5/H2 | Pass | Adaptive vs best fixed +0.02897; fewer queries on average |
| Track B v4 | G5/H3 | Pass | Dynamic vs registered equal +0.11791; paired 95% CI [0.09809,0.13827] |
| Track B v4 | G5/H4 | Pass, qualified | Same reward estimand as H3 plus p95 timing cap; dynamic 0.04517 ms, equal 0.03269 ms |
| Track B v4 | G6 | Pass | Technical freeze + post-run integrity; 356 primary consumed once, 39 reserves untouched |

## 3. Confirmatory Track B v4 execution

The frozen v4 protocol was independently checked before execution. The 45 hash-bound inputs matched; 16 package tests passed; seed-manifest audit and development-only dry run passed; the 395-entry confirmatory ledger was initially unused. The confirmatory runner used a separate mutable execution-ledger copy so that the frozen snapshot remained intact.

The execution used all 356 registered primary roots: 64 G1, 100 G2 Monte Carlo replications, 64 G3, 64 H2, and 64 paired H3/H4 roots. There were no retired roots and no reserves were used. The 39 reserves remain unused. The final post-run audit confirms root ID/seed matches, single use, unchanged frozen source hashes and intact frozen ledger.

### 3.1 Confirmatory estimates

| Test | Main estimate | 95% interval / calibration bound | Registered decision |
|---|---:|---:|---|
| G1 full-horizon vs B1/depth-2 | +0.22520 | [0.16520, 0.28520] | Pass; exceeds +0.02 margin |
| G2 `V_BA` RMSE | 0.01016 | upper 95% 0.01120 | Pass; below 0.025 |
| G2 EVPI RMSE | 0.01016 | upper 95% 0.01120 | Pass; below 0.025 |
| G2 `R_comp(B1)` RMSE | 0.01466 | upper 95% 0.01611 | Pass; below 0.025 |
| G2 `R_total(B1)` RMSE | 0.01144 | upper 95% 0.01258 | Pass; below 0.025 |
| G3 oracle vs equal | +0.09809 | [0.07934, 0.11737] | Pass; oracle diagnostic only |
| H2 adaptive vs best fixed | +0.02897 | [0.02149, 0.03644] | Pass; adaptive avg 2.03125 vs 3 queries |
| H3 dynamic vs equal | +0.11791 | [0.09809, 0.13827] | Pass; exceeds +0.01 margin |
| H4 dynamic vs equal | +0.11791 | [0.09809, 0.13827] | Pass; same estimand as H3, both p95 under 10 ms |

H2's one-sided paired t-test against the −0.02 non-inferiority null was `t(63)=13.005`, `p=8.41×10⁻²⁰`, Holm adjusted `2.52×10⁻¹⁹`. H3/H4 one-sided tests against zero were `t(63)=11.266`, `p=4.88×10⁻¹⁷`, Holm adjusted `9.76×10⁻¹⁷`. G1's one-sided test against its +0.02 margin was `t(63)=6.800`, `p=2.23×10⁻⁹`.

**Redundant estimand note:** H4's reward endpoint is the same as H3; H4 adds end-to-end p95 runtime feasibility. This was the frozen registered design. In a future protocol, H4 should be represented as a joint operating-constraint criterion or changed to an independent time-constrained performance estimand rather than treated as a replication.

## 4. Robustness findings and caveats

The main exploratory report is `Exploratory_Robustness_Report_v1.md`.

1. **Against a stronger fixed-prior allocator:** on 2,000 roots per screen-sensitivity level, the dynamic allocator advantage ranged from +0.00631 at true screen sensitivity 0.60 to +0.04203 at 0.99; every paired bootstrap interval was positive. This is exploratory, not confirmatory.
2. **Equal-share discreteness:** the registered round-robin equal policy assigns diagnostic units `[2,2,1,1]`, completing two projects; partial pairs do not improve parity reward. Thus the headline H3 contrast is materially larger than the dynamic-vs-fixed-prior contrast. The manuscript reports both and recommends a stronger pair-aware baseline in the next preregistration.
3. **Pair-complete rotating reference:** dynamic also exceeded a rotating three-project pair-complete allocation, but that comparator randomly rotates the omitted project and is not a learned or optimized fixed policy. Do not describe it as the strongest non-adaptive method.
4. **Weight ablation:** with the same 2,000 roots, weights 0.25, 0.5, 0.75 and 1 induced the same selected project ranking and identical mean return 0.72827. This task identifies only zero versus positive weight, not the exact value 0.5.
5. **Stopping cost:** the adaptive policy wins at registered cost 0.03 and at tested costs 0.06 and 0.10, but loses to the no-query policy at cost 0.15 because it has no pre-screen skip decision. H2's confirmatory cost remains 0.03.
6. **Invalidated v2 ablation:** the initial paired v2 generator copied one latent quality/screen outcome across four projects within each root. It is quarantined and excluded. Only corrected v3 is reported.

## 5. Publication strategy

### Manuscript A — Track A negative study

Use `TrackA_Manuscript_Draft_v3.md` as the starting point. It contains the original preregistered results, post-hoc analyses clearly labelled, detailed CRR limitations and the bounded E6 forgetting result. It should not be merged into Track B v4 confirmatory estimates. The key contribution is a transparent preregistered negative evaluation and evaluation checklist, not a positive controller claim.

### Manuscript B — Track B v4 synthetic stress test

Use `TrackB_v4_Confirmatory_Manuscript_Draft_v1.md`. It documents the new benchmark, confirmatory results, limited comparator scope, and post-confirmatory robustness tests. It must retain the parity-task limitation, discrete equal-share caveat, H3/H4 estimand dependence, and fixed-prior comparisons. No superiority claim against BMPS, dynamic VOC, IDS or BAMCP is supported.

### Why two manuscripts are preferable

The studies differ in environment, hypotheses, baseline scope and direction of evidence. A single integrated article risks presenting Track B v4 as if it repaired or validated Track A. Separate papers with a short AETHER overview/cross-track synthesis maintain continuity while keeping claims and seed families distinct. A single umbrella article is possible only if a target venue and editor-facing rationale justify the scope, and it should contain two clearly separated studies.

## 6. Remaining author-owned publication tasks

The technical and drafting stages are complete. The project is **not yet submitted** and must not be labelled submission-ready until these tasks are completed:

- Independent domain-expert review of formal assumptions, implementation, and baseline fairness.
- Supervisor/coauthor review and approval of all results and text.
- Final author list, affiliations, contributions and corresponding-author details.
- Funding, conflicts, acknowledgments and final AI-use disclosure under target-venue policy.
- Institutional AI-use policy check, university IP ownership review, code/data release permissions.
- Target journal/conference selection, formatting, page limits, anonymization, artifact policy and submission dates.
- Independent clean-room reproduction by someone other than the implementer.

## 7. Release index

- Track A manuscript: `manuscript/TrackA_Manuscript_Draft_v3.md`
- Track B v4 manuscript: `manuscript/TrackB_v4_Confirmatory_Manuscript_Draft_v1.md`
- Robustness report: `reports/Exploratory_Robustness_Report_v1.md`
- Submission checklist: `reports/Submission_Readiness_Checklist.md`
- Confirmatory summary: `results/confirmatory_summary_v4.json`
- Independent statistical analysis: `results/confirmatory_analysis_v4.json`
- Post-run integrity audit: `results/postrun_integrity_audit_v4.json`
- Frozen source: separate archive `AETHER_TrackB_Redesign_v4_G1_G6_Frozen_2026-11-30.zip` (unaltered)
- Execution ledger: `seed_use_ledger_v4_execution.json`
