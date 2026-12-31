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
