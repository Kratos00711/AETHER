# P11 — Related-work, novelty and publication-positioning audit

**Audit date:** 29 November 2026  
**Scope:** Public web literature search focused on rational metareasoning, value of computation/information, MCTS, multi-agent compute allocation, IDS/KG/BAMCP, and the names AETHER/TRIAGE.  
**Status:** Preliminary literature audit complete; not a legal trademark search, exhaustive systematic review, or independent expert review.

## Executive assessment

**AETHER/TRIAGE should not be presented as a first or uniquely named framework.** The core ingredients are established: rational metareasoning, value of computation, value of computational information, Bayesian value-of-information policies, IDS, knowledge gradient, Bayes-adaptive MCTS, and decentralized multi-agent metareasoning. A 2026 paper titled *Search as Computation Allocation* formalizes a general terminal computation-allocation problem and explicitly relates value of computation to information and knowledge gradient. A separate 2026 arXiv paper uses the exact name **TRIAGE** for prospective metacognitive control under a shared token budget in LLM task portfolios.

The current project differs in important ways: it studies sequential interactive decisions in a repeated Bayesian game, where actions affect external rewards and the environment; it routes between simulation-based THINK, information-gathering PROBE, and ACT; and it allocates a shared simulation budget among agents under deadlines. Tuisov's stated terminal-only evaluation does not model intermediate actions that change object-level utility or deliberation interleaved with execution. The LLM TRIAGE benchmark instead commits an upfront plan over a heterogeneous task portfolio and token budget. These distinctions are real, but they do not by themselves establish novelty.

The empirical evidence further narrows the paper's claims: P9 H1–H5 all fail their pre-registered primary gates. The most defensible positive result is the lower cumulative regret of λ=0.90 forgetting versus no forgetting in four synthetic shift regimes; BOCPD detection still fails at its registered threshold. A full algorithm-superiority paper is therefore not supported by the current evidence.

## Closest prior work and overlap assessment

| Prior work | What it already establishes | Relationship to this project | Implication |
|---|---|---|---|
| Russell & Wefald, *Principles of Metareasoning* (1991) / *Do the Right Thing* (1991) | Rational metareasoning: choosing computations based on expected decision benefit and computational cost | Foundation for THINK and stopping/compute allocation | Do not claim the general idea of compute-aware reasoning as new |
| Halpern & Pass, *I Don't Want to Think About it Now* (KR 2010; arXiv 2011) | Costly computation in decision theory and a formal value of computational information | Direct conceptual overlap with computation cost and information value | The EVPI/R_comp split must be positioned as an operational diagnostic, not a new general theory of computational information |
| Callaway et al., *Learning to Select Computations* (UAI 2018) | Bayesian metalevel policy search; value of information bounded between myopic VOI and VPI; computation allocation between competing options and planning | Directly overlaps with THINK routing and value-based computation allocation | Compare against BMPS or explain why the current heuristic is materially different; P9 H2 fails |
| Sezener & Dayan, *Static and Dynamic Values of Computation in MCTS* (UAI 2020) | Explicit computation values based on their impact on eventual action quality; non-myopic future computation and future actions | Directly overlaps with MCTS simulation value and the idea of future computation reuse | H_eff is not a novelty claim by itself; compare with dynamic VOC |
| Carlin & Zilberstein, *Bounded Rationality in Multiagent Systems Using Decentralized Metareasoning* (2012) | Multi-agent metareasoning for several agents solving components of a larger problem, including decentralized monitoring and coordination | Prior art for multi-agent compute coordination | Shared-budget allocator needs a precise distinction and stronger empirical results; P9 H3 fails |
| Langlois et al., *Metareasoning Structures, Problems, and Modes for Multiagent Systems: A Survey* (IEEE Access 2020) | Survey and taxonomy of multi-agent metareasoning structures, problems, and control modes | Establishes a mature multi-agent metareasoning literature | Must position against this taxonomy; cannot claim the general multi-agent metareasoning problem is new |
| Russo & Van Roy, *Learning to Optimize via Information-Directed Sampling* (Operations Research 2018) | IDS selects actions using a regret-to-information ratio and has regret guarantees | Directly related to information-aware action selection and the new IDS baseline | The project must compare with canonical IDS carefully; current one-step IDS is only a baseline, not a novel replacement |
| Frazier, Powell & Dayanik, *The Knowledge-Gradient Policy for Correlated Normal Beliefs* (2009) | Sequential value-of-information acquisition under Bayesian beliefs | Directly related to KG and PROBE value | The PROBE rule must be distinguished from KG/VOI, not described as the first such idea |
| Guez, Silver & Dayan, *Scalable and Efficient Bayes-Adaptive Reinforcement Learning Based on MCTS* (JAIR 2013) | BAMCP: sample models from beliefs and perform MCTS for approximate Bayes-adaptive planning | Directly related to B8 and model-uncertainty planning | B8 is an approximate baseline, not a novel Bayes-adaptive planner |
| Tuisov, *Search as Computation Allocation* (arXiv:2607.27871, 2026) | Terminal computation-allocation model with fixed-budget, cost-sensitive and certification objectives; distinguishes information from decision value; relates simple-regret VOC to KG | Very close to the general compute/information allocation framing | Cite prominently. The useful distinction is that this project is online/interactive and actions change object-level utility, while Tuisov's terminal-only scope excludes that case |
| Al Nazi & Dipta, *TRIAGE: Evaluating Prospective Metacognitive Control in LLMs under Resource Constraints* (arXiv:2605.13414v2, 2026) | Prospective task selection, sequencing and per-task compute allocation under a shared token budget | Direct name collision and adjacent portfolio-level resource allocation problem | Do not use TRIAGE as a distinctive public-facing framework name. Explain the different sequential Bayesian-game setting |

## Mathematical positioning of the regret decomposition

The identity

\[
R_{\mathrm{total}} = \underbrace{\left(\mathbb{E}_{\theta}[\max_a Q_\theta(a)]-\max_a\mathbb{E}_{\theta}[Q_\theta(a)]\right)}_{\mathrm{EVPI}_\theta}
+\underbrace{\left(\max_a\mathbb{E}_{\theta}[Q_\theta(a)]-\mathbb{E}_{\theta}[Q_\theta(\hat a)]\right)}_{R_{\mathrm{comp}}}
\]

is an exact add-and-subtract decomposition once the clairvoyant, Bayes-optimal, and compute-limited values are defined. It is useful and interpretable, but its algebraic form is not, by itself, a sufficient novelty claim. EVPI, Bayes risk, simple regret, and value-of-computation are established concepts. The contribution would need to be a new theorem or a validated operational use of the decomposition in a setting not covered by prior metareasoning/VOI work.

The CRR ratio

\[
\mathrm{CRR}=\frac{R_{\mathrm{comp}}}{R_{\mathrm{comp}}+\mathrm{EVPI}_\theta}
\]

is a project-defined normalized diagnostic. This search did not find the exact same ratio in the cited sources, but that does not establish novelty. Its predictive hypothesis H5 fails on the 120 held-out regimes (Spearman ρ=-0.250, 95% CI [-0.439,-0.046]). It should be reported as a tested diagnostic that did not generalize, not as a validated allocation index.

## Naming audit

### TRIAGE

The exact acronym/name is already used by the 2026 arXiv paper *TRIAGE: Evaluating Prospective Metacognitive Control in LLMs under Resource Constraints* (Al Nazi & Dipta, arXiv:2605.13414v2). That paper studies upfront selection, sequencing, and per-task compute allocation under a shared token budget. It is not the same algorithm or environment, but the topical and naming overlap is strong. **Recommendation:** keep TRIAGE as a historical internal codename if required by the frozen master plan, but do not present it as a unique framework name in the paper title or abstract. Use a descriptive paper title and explicitly cite the 2026 TRIAGE work.

### AETHER

The name is also crowded. A published 2018 *Bioinformatics* paper is titled *Aether: Leveraging Linear Programming for Optimal Cloud Computing in Genomics* (DOI 10.1093/bioinformatics/btx787), directly using the Aether name for compute-resource allocation. Zhu et al. published *Aether: Geometric-Aware Unified World Modeling* at ICCV 2025 (pp. 8535–8546; DOI 10.1109/ICCV51701.2025.00799; arXiv:2503.18945), and several current AI projects/companies also use Aether. These are not the same system, but the name is not distinctive in AI/compute research. It can remain the repository/project codename, but should not be relied upon as a unique research identity or trademark. No legal trademark clearance was performed.

## Defensible paper positioning

**Current readiness: not ready for a full algorithmic research-paper submission.** The current results do not support a claim that the proposed controller beats established compute-allocation or information-acquisition baselines, and the core conceptual ingredients have substantial prior art. A workshop/short-paper or negative-results submission may be possible if the venue explicitly values rigorous null results and benchmark methodology, but the current synthetic-only evaluation and lack of independent baseline review remain significant weaknesses. A more honest candidate framing is an empirical evaluation/negative-results paper about the boundary between information uncertainty and finite-computation regret in a sequential, interactive, shared-budget multi-agent decision problem.

Candidate titles (descriptive, not novelty claims):

1. **Separating Information and Computation Regret in Shared-Budget Multi-Agent Decisions: An Empirical Stress Test**
2. **When More Computation Does Not Help: Evaluating Information and Compute Allocation in a Repeated Bayesian Game**
3. **Information, Computation, and Shift Adaptation Under Shared Simulation Budgets**

Potential contributions to state only if the paper provides full definitions and reproducible evidence:

- An operational decomposition of decision loss into information uncertainty and finite-computation loss for a repeated Bayesian decision problem.
- A reproducible T1/Arena-N testbed and phase-by-phase audit protocol comparing THINK, PROBE, ACT, IDS, KG, BAMCP-style planning, and shared-budget allocators.
- A careful empirical map of where the proposed decomposition-guided policies fail: estimator tolerance, non-inferiority, global-vs-equal allocation, PROBE value, and CRR prediction.
- A positive but bounded result for exponential forgetting under the tested synthetic shift regimes, alongside a negative BOCPD detection result.

Do **not** claim firstness, state-of-the-art, universal CRR predictive power, superiority of global allocation, or PROBE superiority.

## Work needed before a full research-paper submission

1. **Independent expert review:** have a researcher in rational metareasoning and a researcher in Bayesian decision theory review the exact regret definitions, CRR convention, and P9 estimands.
2. **Stronger baselines:** implement or independently validate BMPS and dynamic VOC; compare IDS, KG, B8/BAMCP, and decentralized multi-agent metareasoning under equal compute and equal wall-clock.
3. **External environments:** add at least one established benchmark beyond synthetic Arena-N/T1. The current testbed is not enough to support broad external validity.
4. **Theory:** either prove a meaningful result for online/interleaved decisions where actions change object-level reward, or explicitly frame the decomposition as a diagnostic identity rather than a new theorem.
5. **Compute fairness:** redesign the global allocator with a fairness/latency constraint and test it under a new preregistered seed family. Do not reuse P9 test seeds.
6. **PROBE:** replace the unvalidated H_eff heuristic with a multi-step decision-value calculation or a carefully bounded approximation; test against exact small-instance DP and BMPS/dynamic VOC.
7. **EVPI estimator:** develop an analytic or exact small-instance oracle and address the remaining noisy multi-step split-sample question.
8. **Shift detection:** recalibrate BOCPD only on development data, then freeze a new protocol and use disjoint test seeds.
9. **Naming and venue:** use a descriptive public title rather than TRIAGE; obtain supervisor feedback and check venue fit before submission.

## Source list

- Russell, S. & Wefald, E. (1991). *Principles of Metareasoning*. Artificial Intelligence 49(1–3), 361–395. DOI: 10.1016/0004-3702(91)90015-C.
- Russell, S. & Wefald, E. (1991). *Do the Right Thing: Studies in Limited Rationality*. MIT Press.
- Halpern, J. Y. & Pass, R. (2010). *I Don't Want to Think About it Now: Decision Theory With Costly Computation*. Proceedings of the Twelfth International Conference on Principles of Knowledge Representation and Reasoning (KR 2010), pp. 182–190; arXiv:1106.2657 (2011).
- Callaway, F., Gul, S., Krueger, P. M., Griffiths, T. L. & Lieder, F. (2018). *Learning to Select Computations*. UAI 2018; arXiv:1711.06892.
- Carlin, A. & Zilberstein, S. (2012). *Bounded Rationality in Multiagent Systems Using Decentralized Metareasoning*. In *Decision Making with Imperfect Decision Makers*, pp. 1–28. DOI: 10.1007/978-3-642-24647-0_1.
- Frazier, P., Powell, W. & Dayanik, S. (2009). *The Knowledge-Gradient Policy for Correlated Normal Beliefs*. INFORMS Journal on Computing 21(4), 599–613. DOI: 10.1287/ijoc.1080.0314.
- Russo, D. & Van Roy, B. (2018). *Learning to Optimize via Information-Directed Sampling*. Operations Research 66(1), 230–252. DOI: 10.1287/opre.2017.1663.
- Guez, A., Silver, D. & Dayan, P. (2013). *Scalable and Efficient Bayes-Adaptive Reinforcement Learning Based on Monte-Carlo Tree Search*. JAIR 48, 841–883. DOI: 10.1613/jair.4117.
- Sezener, E. & Dayan, P. (2020). *Static and Dynamic Values of Computation in MCTS*. UAI 2020, PMLR 124, 31–40.
- Langlois, S. T. et al. (2020). *Metareasoning Structures, Problems, and Modes for Multiagent Systems: A Survey*. IEEE Access 8, 183080–183089. DOI: 10.1109/ACCESS.2020.3028751.
- Tuisov, A. (2026). *Search as Computation Allocation*. arXiv:2607.27871.
- Al Nazi, Z. & Dipta, S. R. (2026). *TRIAGE: Evaluating Prospective Metacognitive Control in LLMs under Resource Constraints*. arXiv:2605.13414v2.
- Luber, J. M. et al. (2018). *Aether: Leveraging Linear Programming for Optimal Cloud Computing in Genomics*. Bioinformatics 34(9), 1565–1567. DOI: 10.1093/bioinformatics/btx787.
- Zhu, H. et al. (2025). *Aether: Geometric-Aware Unified World Modeling*. Proceedings of ICCV 2025, pp. 8535–8546. DOI: 10.1109/ICCV51701.2025.00799; arXiv:2503.18945.

## Search log

The search log and primary URLs are stored in `results/phase11/P11_SEARCH_LOG.json`. The search was performed on 29 November 2026. Search coverage is broad but not exhaustive; no database-by-database systematic review or citation-chaining completeness claim is made.
