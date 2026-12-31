> **Faculty draft — 4 December 2026.** This is a working manuscript based on the frozen AETHER Track B v4 confirmatory study. The underlying historical manuscript and confirmatory evidence have not been altered. Author metadata, independent review, venue formatting, institutional approvals and final author sign-off remain pending.

# Multi-Step Value of Computation and Posterior-Conditioned Shared-Budget Allocation: A Preregistered Synthetic Stress Test

**Authors:** [Author names and affiliations to be completed]  
**Version:** 1.0 internal manuscript draft, 30 November 2026  
**Status:** Confirmatory analysis completed; independent expert review and submission preparation remain pending.  
**Project:** AETHER — Track B v4  
**Companion material:** Frozen preregistration, source package, confirmatory raw outputs, execution ledger, analysis scripts, exploratory robustness report and figures are included in the companion release.

> **Scope statement.** This manuscript reports a preregistered synthetic stress test of multi-step computation and shared-budget allocation. It is not an external benchmark, real-agent study, or demonstration of general superiority. The Track B v4 confirmatory results are independent of earlier Track B v1–v3 results and are not pooled with them. The earlier Track A negative study is a separate companion manuscript and is summarized only for project-level context in the accompanying synthesis document.

## Abstract

An agent may defer a decision because its posterior model of the environment is uncertain, because its current computation has not yet identified a high-value action, or because both sources of uncertainty interact. A useful evaluation must distinguish information value from computation value and must test whether computation has genuinely non-myopic value before comparing allocation rules. We present AETHER Track B v4, a preregistered synthetic stress test with complementary diagnostics. A terminal parity decision remains at chance accuracy until both diagnostic bits are observed, so a screen has value only through the option to perform a later pair of computations. This construction creates a deliberate gap between shallow lookahead and a full-horizon metalevel planner. In a separate four-project setting, a shared query budget creates a posterior-conditioned allocation problem.

The v4 protocol registered 64 primary roots for the multi-step test, 100 independent Monte Carlo replications for estimator calibration, 64 roots for an oracle headroom diagnostic, and 64 roots each for the adaptive stopping and paired allocator comparisons. All 356 primary roots were executed once; 39 registered reserve roots remained unused. The full-horizon planner improved normalized reward over both B1 and depth-2 expectimax by 0.2252 (paired 95% bootstrap interval [0.1652, 0.2852]). All four estimator RMSE upper 95% bounds were below the 0.025 calibration tolerance. The latent-quality oracle improved macro-normalized return over the registered equal-share allocator by 0.09809 (95% interval [0.07934, 0.11737]); this is a privileged upper-bound diagnostic, not a deployable policy. Adaptive stopping exceeded the best fixed-budget baseline by 0.02897 net utility (95% interval [0.02149, 0.03644]) while using 2.03 rather than 3 query units on average. The posterior-conditioned allocator exceeded the registered equal-share baseline by 0.11791 normalized return (95% interval [0.09809, 0.13827]). Under the registered 10 ms end-to-end p95 cap, measured p95 latency was 0.0452 ms for dynamic allocation and 0.0327 ms for equal split. The registered H2/H3/H4 family passed Holm-adjusted one-sided tests.

These results establish the intended multi-step and allocation effects in the designed synthetic environment, not in external domains. The equal-share baseline allocates indivisible diagnostic pairs as [2,2,1,1], completing only two projects; exploratory comparisons against a fixed-prior allocator show a smaller but positive dynamic advantage. A separate cost sensitivity analysis shows that the frozen stopping rule loses to no computation at the highest tested query price because it cannot skip the initial screen. The allocator score is also insensitive to the exact positive blend weight over the tested grid. We report these limitations explicitly and make no claim of superiority over excluded literature methods or real-world generalization.

**Keywords:** rational metareasoning; value of computation; Bayesian planning; computational regret; information value; adaptive stopping; shared compute allocation; preregistration.

---

## 1. Introduction

Planning systems routinely spend internal resources before returning an action. Search, simulation, model evaluation, and information acquisition can improve decisions, but they compete with limited budgets and may have delayed effects. The key methodological challenge is that a decision can remain uncertain for different reasons. Additional computation may resolve uncertainty about which action is best under the current posterior. New observations may instead improve the posterior itself. A controller that treats these sources as interchangeable risks spending computation where only information can help, or acquiring information whose value cannot be realized within the remaining horizon.

Rational metareasoning treats computation as an action whose value depends on how it changes the eventual decision [1,3,4]. Value-of-computation methods have been developed for sequential planning and Monte Carlo tree search, including approaches that account for future computations and non-immediate actions [5,6]. Learning-to-select-computation policies address the intractability of optimal metalevel control [3]. Bayesian adaptive planning methods such as BAMCP sample models and search over histories using Monte Carlo tree search [10]. These lines of work motivate a disciplined test: before proposing an allocation policy, demonstrate that the test environment contains a real multi-step computation opportunity and compare under meaningful resource constraints.

AETHER grew out of a broader framework that separates information-driven regret from regret due to finite computation. Its original Track A evaluation (P0–P11) was preregistered and negative: all five primary hypotheses failed. A later audit identified a one-step testbed mismatch in which the posterior-mean action value estimated by rollouts could be evaluated directly. Track B v1–v3 attempted to create a harder stateful setting, but the original Track B G1 gate still failed because shallow expectimax solved the chosen instances. Those failures are retained as historical evidence; none of their data is pooled with the present study.

Track B v4 is a newly designed synthetic stress test with two components. First, a complementary-diagnostic chain makes the terminal reward depend on both diagnostic bits. Until both bits are known, an unobserved fair bit leaves parity accuracy at 0.5. A screen is therefore useful only because it predicts whether a subsequent pair of diagnostics is worth buying. Second, a four-project environment allocates a shared query budget among independent projects after observing screens. The dynamic method ranks projects by a blend of prior and posterior-conditioned marginal values. The study asks:

1. Does a full-horizon planner outperform one-step and depth-2 planning when value is deliberately delayed across a three-computation chain?
2. Do the regret-decomposition estimators recover known exact targets at the registered tolerance?
3. Is there privileged oracle headroom for shared allocation?
4. Does adaptive stopping achieve non-inferiority to the best fixed budget while using fewer queries?
5. Does posterior-conditioned allocation outperform the registered equal-share policy under equal query budgets and under an end-to-end time cap?

The contribution is a fully disclosed, preregistered synthetic benchmark and its confirmatory record. We do not claim that the regret decomposition, adaptive stopping, or allocation principles are new. Nor do we claim that the v4 methods outperform BMPS, dynamic VOC, canonical IDS, independent BAMCP, or any real-world system. Those named methods remain outside the declared v4 comparator scope.

## 2. Related work

### 2.1 Rational metareasoning and computation selection

Russell and Wefald formulate computation as a decision problem, where an internal computation is valuable insofar as it changes the eventual action [1]. Hay et al. develop a theory of selecting computations and applications in decision-making [4]. Callaway et al. introduce Bayesian metalevel policy search (BMPS), learning a computation-selection policy from metalevel features and evaluating stopping and allocation problems [3]. BMPS is an important adjacent method; it is explicitly excluded from the v4 comparator set because a faithful implementation was not completed. We do not use a proxy under its name.

### 2.2 Dynamic value of computation in planning

Sezener and Dayan define static and dynamic values of computation for MCTS and show how computation values can account for future computations and non-immediate actions [6]. The present v4 construction shares the concern that immediate computation value can miss delayed utility, but it is a small exact finite-horizon stress test rather than an MCTS benchmark. It does not compete with or reproduce their algorithms. Tolpin and Shimony study MCTS based on simple regret [5], while Lin et al. study metareasoning for planning under uncertainty [7].

### 2.3 Information-directed and Bayesian planning methods

Information-directed sampling chooses actions by balancing squared expected one-period regret against information about the optimal action [9]. BAMCP uses posterior model sampling inside MCTS and backs up sampled trajectories through a search tree [10]. These algorithms address different control objects and require faithful, nontrivial implementations; canonical IDS and independent BAMCP are not included in v4. The earlier Track A package also documented the absence of faithful BMPS, dynamic VOC and BAMCP comparators. This is a limitation, not a basis for claiming superiority.

Recent work continues to explore computation allocation from several perspectives. Tuisov formalizes terminal computation-allocation with Bellman equations for fixed budgets, priced computation and certification, and relates VOC to information quantities under different losses [13]. Muppidi et al. study state-dependent planning budgets in real-time reinforcement learning where deliberation itself delays the environment [14]. Massas and Indelman derive deterministic anytime bounds for robust MCTS and root-action certification [15]. Kowalski et al. study dynamic numbers of determinizations and nonuniform simulation allocation in ensemble determinization MCTS [16]. These are relevant neighboring approaches, but their objectives, algorithms and testbeds differ from the deliberately small parity stress test here.

## 3. Formal framework

Let `D` denote available observations and let `θ` be a latent environment or opponent model with posterior distribution `p(θ | D)`. Let `Q_a(θ)` be the value of action `a` under model `θ`.

The expected value of perfect information about `θ` is

\[
EVPI_\theta(D)=\mathbb{E}_{\theta\mid D}\left[\max_a Q_a(\theta)\right]
-\max_a\mathbb{E}_{\theta\mid D}[Q_a(\theta)].
\]

For a finite-computation policy that returns action `a_c`, define computational regret relative to the posterior-mean optimal action as

\[
R_{comp}(a_c;D)=\max_a\mathbb{E}_{\theta\mid D}[Q_a(\theta)]
-\mathbb{E}_{\theta\mid D}[Q_{a_c}(\theta)].
\]

The total gap to the model-clairvoyant action is

\[
R_{total}(a_c;D)=EVPI_\theta(D)+R_{comp}(a_c;D),
\]

provided that the comparator and expectation conventions are aligned. This is an add-and-subtract identity under the declared posterior-mean action-value setup, not a general decomposition for arbitrary posterior-sampled planners. If a planner samples `θ` and uses that same draw to select its action, action and latent model can remain dependent conditional on `D`; the above computational-regret definition cannot be applied unchanged. The Track A audit records this qualification.

A proposed diagnostic ratio is

\[
CRR=\frac{R_{comp}}{R_{comp}+EVPI},
\]

when the denominator is strictly positive. It is undefined when both components are zero and can be degenerate at the boundaries. Track A's confirmatory test of CRR as a savings predictor failed; this v4 paper does not use CRR as an allocation index. V4 evaluates posterior-conditioned marginal terminal value directly.

## 4. Track B v4 environment and methods

### 4.1 Single-project complementary diagnostic chain

Each project has a latent quality class `Z ∈ {high, low}` with prior probability 0.5 for high. The project has two independent fair latent binary diagnostic bits. Its terminal action predicts their XOR. One screen computation has sensitivity and specificity 0.95. Conditional on quality class, each diagnostic is a binary symmetric channel with accuracy

\[
q_Z=\begin{cases}0.99,&Z=high,\\0.51,&Z=low.\end{cases}
\]

If either bit remains unobserved, that fair bit makes the best parity prediction correct with probability 0.5. After both diagnostics, accuracy is

\[
\frac12+\frac12(2q_Z-1)^2.
\]

The expected accuracy after completing the screen-plus-two-diagnostic plan is 0.7402. The one-step and depth-2 policies cannot reach the terminal reward improvement and remain at 0.5. Perfect information yields 1.0. Thus the exact targets are `V_BA=0.7402`, `V_PI=1.0`, `EVPI=0.2598`, `R_comp(B1)=0.2402`, and `R_total(B1)=0.5`; the decomposition closes exactly.

This environment is deliberately designed to make the first computation non-myopic: the screen does not itself improve parity accuracy but predicts whether the two subsequent computations are worth purchasing. The construction is an adversarial test of shallow lookahead, not a model of all practical tasks.

### 4.2 Multi-project shared-budget allocation

Four independent projects have known stakes `(1.0, 1.1, 0.9, 1.2)`. A shared budget of ten query units first purchases one screen per project, leaving six diagnostic units. A project must receive both diagnostic queries to improve terminal parity accuracy. Partial diagnostic pairs do not improve terminal accuracy.

The registered equal-share rule allocates diagnostic units `[2,2,1,1]`, with deterministic remainder to the lowest project identifiers, completing two projects. The dynamic allocator selects three projects using a score that blends prior expected marginal value and screen-conditioned posterior marginal value with the development-selected weight `w=0.5`. The fixed-prior allocator ranks by prior expected value. The oracle ranks by latent quality and is a privileged upper-bound diagnostic only.

The public controller receives project stakes and screen observations, not the latent quality labels. The evaluator retains latent labels for reward scoring. All paired comparisons use shared root states and screen observations.

### 4.3 Adaptive stopping

At the registered query cost of 0.03 per unit, the stopping rule screens first, then completes both diagnostics only if posterior expected incremental terminal value exceeds twice the query cost. It is compared with the best fixed query budget among 0, 1, 2 or 3 query units. Net utility is terminal reward less query costs.

The rule does not include a pre-screen decision to skip the screen. That limitation is important at higher query prices and is examined only in post-confirmatory cost sensitivity analysis.

### 4.4 Baselines and restricted scope

The included G4 comparator set is B1, exact depth-d expectimax, fixed prior allocation, equal split, posterior-conditioned dynamic allocation and an oracle diagnostic. G4 used 16 tuning and 16 disjoint held-out roots; depth candidates were `{1,2,3}` and allocator weights were `{0,0.5,1}`. Selected values were depth 3 and `w=0.5`. Held-out normalized returns were 0.50000 (B1), 0.50000 (depth 2), 0.71020 (depth 3), 0.66301 (fixed prior), 0.62867 (equal split), 0.71444 (dynamic) and 0.71444 (oracle). This is a restricted parity/tuning audit, not a formal superiority claim.

BMPS, dynamic VOC, canonical IDS and independent BAMCP are excluded. No proxy is labelled as one of these methods. Consequently, this paper cannot claim superiority over them.

## 5. Preregistration and execution

The preregistration and seed allocation were frozen before confirmatory execution. The registered sample sizes were 64 primary roots for G1, G3, H2 and the paired H3/H4 family, plus seven reserve roots per group; G2 used 100 independent replications at `M=2048`, plus eleven reserve replications. The total manifest contained 395 entries: 356 primary roots and 39 reserves.

A clean-room audit verified all 45 hash-bound freeze inputs, the exact frozen file set, the confirmatory seed audit and the development-only dry run. The confirmatory run used a separate mutable execution ledger so that the frozen snapshot remained immutable. Roots were consumed in deterministic chunks of eight. The run consumed each of the 356 primary roots once, used no reserve roots, retired no roots, and wrote checkpoints for all five groups. A post-run audit verified the exact primary root IDs and seed values against the manifest, no duplicate root consumption, unchanged frozen ledger, and unchanged freeze hashes.

The primary family was H2/H3/H4 with one-sided familywise alpha 0.05 and Holm step-down correction. The G5 power-planning calculation used conservative one-sided Bonferroni alpha 0.05/3. All exploratory analyses were run after confirmatory outcomes and use disjoint fresh seed families.

## 6. Confirmatory results

### 6.1 G1: multi-step necessity

Across 64 independent roots, the full-horizon planner improved normalized reward over B1 and depth-2 expectimax by 0.22520. The paired root bootstrap 95% interval was `[0.16520, 0.28520]` and the paired-root standard deviation was 0.24142. The registered improvement margin was 0.02; the lower interval endpoint exceeded zero, and the one-sided paired t-test against the 0.02 margin gave `t(63)=6.800`, `p=2.23×10⁻⁹`. G1 passed.

[Figure 1: `../figures/fig1_g1_multistep_effect.png`]

### 6.2 G2: estimator calibration

The calibration used 100 independent replications with 2,048 episodes per replication. Every upper 95% RMSE bound was below the registered 0.025 threshold, and maximum absolute decomposition closure error was zero.

| Quantity | Exact target | RMSE | Upper 95% RMSE bound |
|---|---:|---:|---:|
| `V_BA` | 0.74020 | 0.01016 | 0.01120 |
| `EVPI` | 0.25980 | 0.01016 | 0.01120 |
| `R_comp(B1)` | 0.24020 | 0.01466 | 0.01611 |
| `R_total(B1)` | 0.50000 | 0.01144 | 0.01258 |

G2 passed for these exact small-instance targets. This does not establish calibration on large or externally grounded environments.

[Figure 2: `../figures/fig2_g2_calibration.png`]

### 6.3 G3: oracle headroom

Across 64 paired roots, the latent-quality oracle improved macro-normalized return over equal split by 0.09809 (paired SD 0.07651; 95% bootstrap interval `[0.07934, 0.11737]`). This exceeds the 0.01 margin. G3 passed as an oracle headroom diagnostic only. It does not establish that a deployable method can attain oracle performance.

### 6.4 H2: adaptive stopping

The adaptive policy achieved a mean net-utility advantage of 0.02897 over the best fixed query budget, with a paired 95% interval `[0.02149, 0.03644]` across 64 roots. It used 2.03125 query units on average compared with three for the fixed-3 baseline. The one-sided test against the non-inferiority null of −0.02 gave `t(63)=13.005`, `p=8.41×10⁻²⁰`; the Holm-adjusted p-value was `2.52×10⁻¹⁹`. H2 passed.

### 6.5 H3 and H4: posterior-conditioned allocation

The dynamic allocator's paired improvement over the registered equal-share policy was 0.11791 normalized return (paired SD 0.08373; 95% bootstrap interval `[0.09809,0.13827]`, `n=64`). The point estimate exceeded the registered +0.01 margin and the lower interval endpoint exceeded zero. The one-sided test gave `t(63)=11.266`, `p=4.88×10⁻¹⁷`; the Holm-adjusted p-value was `9.76×10⁻¹⁷`. H3 passed.

H4 uses the same registered outcome estimand as H3 and adds an end-to-end p95 latency requirement. It is therefore not an independent replication of the allocation reward effect. In the timing benchmark, which ran 5,000 episodes per method and included root creation, controller/allocator work, diagnostic state transitions and terminal scoring, dynamic allocation had p95 latency 0.04517 ms and equal split 0.03269 ms. Both were below the 10 ms cap. H4 passed its combined outcome-and-runtime criterion.

The adaptive stopping timing diagnostic had p95 latency 0.005879 ms versus 0.005528 ms for fixed-3; H2 did not assert that adaptive stopping was faster.

[Figure 3: `../figures/fig3_g5_primary_effects.png`]  
[Figure 4: `../figures/fig4_h4_runtime.png`]

### 6.6 G4 and G6 closeout

G4 passed only under its restricted comparator scope and the declared tuning-parity criterion. The excluded literature methods remain outside the evidence base. G6 passed as a technical freeze and post-run integrity audit: 395 registered entries, 356 primary roots consumed once, 39 reserve roots unused, zero retired roots, and all file/hash/seed-ledger checks passed. G6 is an integrity result, not an outcome hypothesis.

## 7. Exploratory robustness and ablations

All results in this section were generated after confirmatory execution using fresh, disjoint seeds. They do not change the confirmatory decisions.

### 7.1 Screen-model misspecification and fixed-prior comparison

With 2,000 fresh roots at each true screen sensitivity in `{0.60,0.75,0.90,0.95,0.99}`, the dynamic policy continued to assume 0.95. Its advantage over the fixed-prior allocator ranged from +0.00631 (95% interval `[0.00405,0.00863]`) at true sensitivity 0.60 to +0.04203 (`[0.03983,0.04431]`) at 0.99. Its advantage over the preregistered round-robin equal split ranged from +0.07603 to +0.11073. It also exceeded a rotating pair-complete reference that completed three projects and omitted one in a root-independent rotation; that reference is not optimized or information-aware.

The size of the comparison against round-robin equal split is influenced by the indivisible pair structure. Its `[2,2,1,1]` allocation completes only two projects; the two single-diagnostic projects receive no terminal parity improvement. The fixed-prior comparison is therefore particularly important. These analyses suggest a signal-conditioned advantage over this fixed-prior rule in this environment, but they remain synthetic and exploratory.

[Figure 5: `../figures/fig5_allocator_sensitivity.png`]

### 7.2 Signal-weight ablation

The corrected paired v3 analysis reused the same 2,000 independently generated four-project roots for weights 0, 0.25, 0.5, 0.75 and 1. Mean normalized return was 0.68596 at zero weight and 0.72827 for every positive weight. The paired differences for 0.25, 0.75 and 1 versus the frozen 0.5 setting were exactly zero on these roots. The result indicates that, for this task, any positive blend weight selected the same project ranking. It does not identify 0.5 as uniquely optimal; the hyperparameter is effectively a zero-versus-positive switch over this grid.

[Figure 7: `../figures/fig7_signal_weight_ablation.png`]

### 7.3 Query-price sensitivity of the stopping rule

The corrected paired v3 analysis used 2,000 common H2 roots across costs 0.01, 0.03, 0.06, 0.10 and 0.15. At 0.03 the adaptive rule exceeded the best fixed budget by 0.01748; at 0.06 by 0.04874; at 0.10 by 0.02366. At 0.01 both policies chose three queries and had equal net utility. At 0.15, the best fixed policy chose zero queries while the adaptive policy still spent 1.958 queries on average, producing a disadvantage of −0.07424 (95% interval `[-0.07890,-0.06962]`). This exposes the absence of a pre-screen skip decision in the frozen method. It does not retroactively change H2 at the registered cost 0.03.

[Figure 6: `../figures/fig6_stopping_cost_sensitivity.png`]

### 7.4 Exploratory correction and quarantine

An initial paired ablation v2 reused one quality label and one screen observation across all four projects within each root. This construction error invalidated that analysis. Its output and seed manifest are retained in the release under `quarantine/`, with a correction note. The corrected v3 analysis uses independent project-level quality and screen draws within each root and is the only paired weight/cost ablation reported here.

## 8. Discussion

### 8.1 What the positive results establish

Within the designed v4 environment, the confirmatory evidence supports the intended claim that a computation can have delayed complementary value that shallow lookahead misses. The full-horizon planner cleared the registered +0.02 margin against both B1 and depth-2 expectimax. Exact small-instance values were recovered to the registered calibration tolerance. Adaptive stopping was non-inferior to the best fixed budget by the declared margin while using fewer queries on average. The dynamic allocator improved over the registered equal-share policy at equal query budgets and met the end-to-end timing cap.

These results are a proof-of-mechanism for this synthetic structure. They are not evidence that the same effect size will occur in other domains, that the allocation rule is universally optimal, or that the framework outperforms existing literature methods.

### 8.2 Baseline interpretation matters

The equal-share comparator is exactly the preregistered deterministic allocator, but discrete complementary tasks can make partial allocations unproductive. In the four-project setup it completes two projects while the dynamic method completes three. This is part of the specified allocation problem, but it enlarges the observed effect against round-robin equal split. The exploratory fixed-prior comparison narrows the advantage and is a better check of whether screen-conditioned information adds value beyond stakes and prior expectations. A follow-up study should preregister a stronger pair-aware fixed baseline and a non-adaptive budget-allocation policy as primary comparators.

H3 and H4 use the same reward estimand; H4 adds a wall-clock constraint. Their identical effect estimate is by design and should not be described as two independent replications. The Holm family was applied as preregistered, but a future protocol should avoid counting duplicate estimands as if they were separate scientific replications.

### 8.3 Relation to Track A

Track A's five registered primary hypotheses failed. In particular, its CRR predictor did not show the registered positive rank correlation, THINK did not meet non-inferiority, the global allocator lost to equal split at several tested budgets, and PROBE did not beat its registered alternatives. Track A also found that one-step posterior-mean action values could be computed exactly, exposing a testbed mismatch for rollout-based decision-making. The v4 redesign addresses one part of that criticism by deliberately constructing a delayed-complementarity task. It does not repair Track A's historical failures, validate CRR, or establish the Track A decomposition-guided controllers. The two tracks should remain separate empirical studies.

### 8.4 Literature and scope boundary

The results are not compared against faithful implementations of BMPS, dynamic VOC, canonical IDS or independent BAMCP. Their omission is explicitly disclosed in the restricted G4 scope. As a result, no superiority statement relative to these methods is supported. A more comprehensive next study would implement them from original sources, match their intended objective functions, and compare under both equal query and equal wall-clock budgets.

## 9. Limitations and future work

1. **Synthetic construction.** The XOR/parity reward and complementary diagnostic chain are intentionally structured to create non-myopic value. External validity is unknown.
2. **Discrete pair complementarity.** Partial pairs have zero reward, making an unbalanced equal-share rule weak. A stronger pair-aware non-adaptive baseline should be preregistered next.
3. **Oracle interpretation.** G3's latent-quality oracle is privileged and cannot be deployed; it measures headroom only.
4. **Comparator coverage.** BMPS, dynamic VOC, canonical IDS and independent BAMCP are excluded; no claims are made against them.
5. **Estimator scope.** G2 calibrates on exact small-instance targets, not large or misspecified environments.
6. **Stopping limitation.** The frozen stopping policy cannot skip screening; high query prices expose this weakness.
7. **Weight identifiability.** All positive weights induced the same ranking in the tested roots. The continuous value `w=0.5` is not identified as uniquely optimal.
8. **H3/H4 dependence.** H4 reuses the H3 outcome estimand with an additional timing gate, so it is not an independent replication.
9. **Statistical scope.** Confirmatory inference concerns the registered synthetic roots and family only; the exploratory sweeps do not carry the same confirmatory status.
10. **Human review and release.** Independent domain-expert review, venue requirements, final author approvals, institutional AI-use policy, IP permissions and public-release rights remain pending.

A next study should compare dynamic posterior-conditioned allocation against a pair-aware fixed-prior baseline, a non-adaptive allocation tuned on independent development data, and faithful literature comparators. It should add a pre-screen stopping decision, vary diagnostic complementarity, include non-parity reward structures, and evaluate at equal query and equal end-to-end compute. An external application benchmark should be selected before claiming practical generality.

## 10. Conclusion

AETHER Track B v4 passes its registered synthetic G1, G2, G3 and G5 criteria, with G4 passing only under a restricted, disclosed comparator set and G6 passing its technical freeze and post-run integrity audit. The confirmatory experiment supports a multi-step computation effect and positive adaptive stopping and posterior-conditioned allocation effects in the designed parity environment. Exploratory analyses show that the allocation gain is smaller against a fixed-prior policy than against round-robin equal split, that the stopping rule fails at sufficiently high query prices, and that the chosen score blend is not continuously identified. These boundaries matter as much as the positive results. AETHER v4 is a reproducible synthetic proof-of-mechanism, not yet evidence of real-world generalization or superiority over established metareasoning algorithms.

## Declarations

- **Authors and affiliations:** [To be completed by the authors.]
- **Contributions:** [To be completed; do not infer authorship from tool usage.]
- **Funding:** [To be completed.]
- **Conflicts of interest:** [To be completed.]
- **AI assistance:** Software development, experiment design support, execution support, analysis and drafting were AI-assisted. Authors must verify, revise, and accept responsibility for every claim and output; the exact tool disclosure must follow the selected venue's policy.
- **Ethics:** The reported v4 experiment uses synthetic data only and no human participants or personal data. Institutional requirements should still be checked.
- **Data/code availability:** The release package contains the frozen v4 source and preregistration, raw confirmatory outputs, post-run seed ledger, analysis scripts, exploratory data, reports, figures and hash manifest. Public release requires author and institutional IP approval.
- **Preregistration:** Frozen package tag `prereg-freeze-trackB-v4`, commit `4519e5e975873132200d20f94e7ba1f49b57f777`. Confirmatory run ID `AETHER_V4_CONFIRMATORY_2026-11-30`.

## References

[1] Russell, S. J. & Wefald, E. H. (1991). Principles of metareasoning. *Artificial Intelligence*, 49(1–3), 361–395. DOI: 10.1016/0004-3702(91)90015-C.

[2] Halpern, J. Y. & Pass, R. (2010). I don’t want to think about it now: decision theory with costly computation. In *Principles of Knowledge Representation and Reasoning: Proceedings of KR 2010*, 182–190.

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

[13] Tuisov, A. (2026). Search as computation allocation. arXiv:2607.27871. Preprint.

[14] Muppidi, A., Darwish, F., Cope, D., Henriques, J. F. & Foerster, J. N. (2026). Finding the time to think: learning planning budgets in real-time RL. arXiv:2606.26463. Preprint.

[15] Massas, T. & Indelman, V. (2026). Scalable robust MCTS with anytime deterministic optimality guarantees. arXiv:2610.15461. Preprint.

[16] Kowalski, J., Ciężkowski, A., Krzyżyński, A. & Winands, M. H. M. (2026). Dynamic resource allocation for ensemble determinization MCTS. arXiv:2607.13007. Preprint.

---

## Appendix A. Gate decision table

| Gate | Decision | Evidence class | Scope qualification |
|---|---|---|---|
| G1 | Pass | Confirmatory | Complementary parity chain only |
| G2 | Pass | Confirmatory calibration | Exact small-instance targets only |
| G3 | Pass | Confirmatory diagnostic | Privileged latent-quality oracle only |
| G4 | Pass | Development/tuning parity | Restricted comparator set; excluded methods disclosed |
| G5/H2 | Pass | Confirmatory primary family | Cost 0.03; frozen stopping policy |
| G5/H3 | Pass | Confirmatory primary family | Equal-share comparator as preregistered |
| G5/H4 | Pass | Confirmatory primary family | Same reward estimand as H3 plus p95 time cap |
| G6 | Pass | Integrity/freeze and post-run audit | 356 primary consumed, 39 reserves unused |

## Appendix B. Execution and analysis reproducibility

The run was executed in deterministic chunks of eight roots. Raw outputs and their SHA-256 hashes are in `results/` and the execution integrity report. The analysis script computes paired root-level bootstrap intervals (10,000 resamples), one-sided paired t-tests and Holm-adjusted p-values for H2/H3/H4. The independent post-run audit re-verifies seed IDs, seed values, ledger consumption, reserve use, frozen source hashes and group row counts.

```bash
# From the extracted frozen project directory:
PYTHONPATH=src python scripts/verify_freeze_v4.py
PYTHONPATH=src python -m pytest -q -p no:cacheprovider tests

# From the companion execution directory:
python confirmatory/analyze_confirmatory_v4.py
python confirmatory/audit_postrun_v4.py
```

The frozen package is immutable. The execution ledger is a separate working copy to preserve the exact G6 snapshot. Confirmatory roots must not be reused for tuning or robustness analysis.

## Appendix C. Pre-submission checks

- Independent review of the formal decomposition and its conditional assumptions.
- Independent expert review of the synthetic parity construction, algorithm APIs, and the equality/indivisibility of allocation baselines.
- Verify all references, author contributions, and bibliographic metadata.
- Complete authors, affiliations, funding and conflicts.
- Confirm AI-use disclosure requirements for the chosen venue.
- Obtain institutional IP, source-code and public-data-release approval.
- Select target venue; apply its template, word/page limits, anonymization and artifact policies.
- Re-run the clean-room reproduction from the release package on an independent machine/environment.
- Obtain co-author/supervisor sign-off before submission.
