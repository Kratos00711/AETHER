# When Computation Allocation Fails—and When It Can Be Detected: A Preregistered Null Study and a Designed Positive-Control Benchmark

**Authors:** [Author names and affiliations to be completed]  
**Version:** v9.14 integrated Track A/Track B benchmark draft, 6 December 2026  
**Status:** Integrated benchmark draft; Track A confirmatory null result retained, Track B corrected internal replication reported as a designed positive-control stress test; external replication, expert review, author declarations and venue-specific submission preparation remain pending.  
**Project:** AETHER — Track A (P0–P11) and Track B v4  
**Companion material:** Frozen preregistration, source package, confirmatory raw outputs, execution ledger, analysis scripts, exploratory robustness report and figures are included in the companion release.

> **Scope statement.** This paper pairs two deliberately different AETHER studies. Track A is the preregistered negative study: all five registered hypotheses failed in the original repeated-game and asynchronous multi-agent testbeds. Track B v4 is a later, deliberately structured positive-control benchmark designed to test whether an evaluation pipeline can detect delayed, multi-step computation value and posterior-conditioned allocation when those effects are built into a synthetic environment. The two tracks are not pooled, do not share a common estimand, and must not be read as a reversal or validation of Track A. The corrected Track B rerun is an internal replication using a separate implementation and fresh seeds; it is not an independent external confirmation. This is a benchmark and evaluation paper, not a claim of general superiority.

> **Scientific status note (v9.13):** This corrected draft supersedes the affected G1/H2/G4 numerical analyses in the earlier v4 draft. The original evaluator information-leakage defect, the corrected independent implementation, and the prospective replication status are disclosed in Section 5. The corrected runs are not an external-lab replication.

## Revision note (v9.14)

This integrated draft pairs Track A's preregistered null result with Track B v4 as a designed positive-control benchmark. Track B's corrected run is described as an internal replication, not confirmation. The fixed-prior policy that completes three indivisible diagnostic pairs is promoted as the principal fixed comparator; the [2,2,1,1] equal split is demoted to a secondary diagnostic. The dynamic-minus-fixed-prior analysis remains exploratory because that contrast was not preregistered as primary. BMPS and dynamic VOC are not implemented in this revision, and all superiority wording against excluded methods is removed. No external testbed is claimed.

## Abstract

Claims about computation allocation require both negative and positive controls: a method should not be expected to help when the task can already be solved exactly from the current posterior, but an evaluation should detect value when the task genuinely requires a sequence of computations. We present two non-pooled AETHER studies that expose these contrasting cases. In Track A, a preregistered evaluation of decomposition-guided THINK/PROBE/ACT control in a repeated Bayesian game and an asynchronous multi-agent testbed failed all five registered hypotheses. At equal simulation budgets, equal allocation had lower regret than the proposed global allocator at N = 16, 64 and 256 (paired differences 0.034, 0.031 and 0.023 normalized regret), and the held-out Spearman correlation between CRR and compute savings was −0.25 against a required +0.60. A bounded positive result—exponential forgetting under four synthetic shift regimes—does not alter the null verdict.

Track B v4 is a deliberately constructed positive-control benchmark, not a repair or confirmation of Track A. Its complementary-diagnostic chain makes terminal parity accuracy remain at chance until both diagnostic bits are observed; its four-project allocation task makes diagnostic pairs indivisible. A post-execution audit found latent-quality leakage in the original G1, H2 and G4 evaluators. We therefore exclude the affected original estimates and report a fresh corrected internal replication using a standalone implementation and disjoint seeds. The corrected G1 full-horizon planner exceeded B1/depth-2 by 0.21995 (paired 95% bootstrap interval [0.16595, 0.27395]); G2 calibration errors met the registered tolerance; and adaptive stopping exceeded fixed-three by 0.02070 net utility [0.01622, 0.02517]. For allocation, we make the pair-aware fixed-prior policy the principal fixed reference: it completes three whole projects under a fixed, signal-independent rule. On the existing 64-root corrected dataset, dynamic allocation exceeded this reference by 0.03018 (95% bootstrap interval [0.01893, 0.04178]). This comparison was not preregistered as the primary contrast and is therefore exploratory, not confirmatory. The structurally disadvantaged [2,2,1,1] equal split is retained only as a secondary diagnostic.

The corrected Track B results are an internal replication, not an independent confirmation. We do not claim superiority over dynamic value-of-computation methods, BMPS, canonical IDS, BAMCP, or real-world systems; faithful implementations of these literature comparators are outside this benchmark. No external testbed is included, so external validity remains unknown. The paper's contribution is a paired negative/positive-control evaluation record, transparent failure analysis, and a reproducible synthetic benchmark that makes its scope and limitations explicit.

## 1. Introduction

Planning systems routinely spend internal resources before returning an action. Search, simulation, model evaluation, and information acquisition can improve decisions, but they compete with limited budgets and may have delayed effects. The key methodological challenge is that a decision can remain uncertain for different reasons. Additional computation may resolve uncertainty about which action is best under the current posterior. New observations may instead improve the posterior itself. A controller that treats these sources as interchangeable risks spending computation where only information can help, or acquiring information whose value cannot be realized within the remaining horizon.

Rational metareasoning treats computation as an action whose value depends on how it changes the eventual decision [1,3,4]. Value-of-computation methods have been developed for sequential planning and Monte Carlo tree search, including approaches that account for future computations and non-immediate actions [5,6]. Learning-to-select-computation policies address the intractability of optimal metalevel control [3]. Bayesian adaptive planning methods such as BAMCP sample models and search over histories using Monte Carlo tree search [10]. These lines of work motivate a disciplined test: before proposing an allocation policy, demonstrate that the test environment contains a real multi-step computation opportunity and compare under meaningful resource constraints.

AETHER's evidence is best understood as two complementary studies, not as one continuous success narrative. Track A (P0–P11) was a preregistered negative evaluation of decomposition-guided THINK/PROBE/ACT control: all five registered hypotheses failed. Its failures include lower regret for equal allocation at the tested shared simulation budgets and a negative held-out association between CRR and compute savings. A later audit identified a one-step testbed mismatch in which the posterior-mean action value estimated by rollouts could be evaluated directly. Track B v1–v3 then attempted to construct harder stateful settings; their failures are preserved. Track B v4 was subsequently designed as a positive-control stress test with explicit delayed complementarity. It asks whether the benchmark and analysis can detect multi-step computation value under a construction where such value is deliberately present. It does not validate the Track A framework, rescue its failed hypotheses, or demonstrate general superiority.

Track B v4 is a newly designed synthetic stress test with two components. First, a complementary-diagnostic chain makes the terminal reward depend on both diagnostic bits. Until both bits are known, an unobserved fair bit leaves parity accuracy at 0.5. A screen is therefore useful only because it predicts whether a subsequent pair of diagnostics is worth buying. Second, a four-project environment allocates a shared query budget among independent projects after observing screens. The dynamic method ranks projects by a blend of prior and posterior-conditioned marginal values. The study asks:

1. Does a full-horizon planner outperform one-step and depth-2 planning when value is deliberately delayed across a three-computation chain?
2. Do the regret-decomposition estimators recover known exact targets at the registered tolerance?
3. Is there privileged oracle headroom for shared allocation?
4. Does adaptive stopping achieve non-inferiority to the best fixed budget while using fewer queries?
5. Does posterior-conditioned allocation outperform the registered equal-share policy under equal query budgets and under an end-to-end time cap?

The contribution is a paired evaluation record: a preregistered negative study (Track A) and a deliberately constructed positive-control benchmark (Track B v4), with frozen source evidence, an explicit evaluator-defect audit, and a corrected internal replication. The positive-control label describes the role of Track B's designed task—not an external validation or an independent confirmation. We do not claim that the regret decomposition, adaptive stopping, or allocation principles are new. Nor do we claim that the v4 methods outperform BMPS, dynamic VOC, canonical IDS, independent BAMCP, or any real-world system. Those named methods remain outside the declared v4 comparator scope.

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

## 4. Track A: preregistered null study

Track A is reported as the negative-control study in this paired evaluation. Its confirmatory protocol covered a repeated Bayesian game (T1) and an asynchronous multi-agent boss-fight abstraction (Arena-N). The study preregistered five hypotheses and froze code, configurations, runtime and test seeds. All five confirmatory gates failed. At equal simulation budget, equal split had lower regret than the proposed global allocator at N = 16, 64 and 256, with paired normalized-regret differences of 0.034, 0.031 and 0.023, respectively. The held-out Spearman association between pilot CRR and compute savings was −0.25, against the preregistered requirement of +0.60. The registered H5 direction and the observed relationship therefore do not support CRR as a predictive allocation signal in these testbeds.

A bounded positive result was observed for exponential forgetting (λ = 0.90), which reduced cumulative regret relative to no forgetting in four synthetic shift regimes. This is a limited mechanism-specific result and does not change the five-hypothesis null verdict. Separately, post-hoc analyses diagnosed a one-step testbed mismatch: in one setting, the rollout-greedy quantity was the posterior-mean action value and could be evaluated directly. In a fresh synthetic-state diagnostic, 48 rollout simulations agreed with exact posterior-mean greedy selection in 51.9% of cases. This diagnostic is exploratory and is not a reconstruction of the original E2/E3/E5 decisions; archived outputs do not contain the decision-level posterior states needed to estimate what fraction of the original gaps would disappear under exact evaluation.

Track A therefore serves as a negative control for broad claims that a regret decomposition or CRR-driven controller necessarily improves shared-budget allocation. Its null result is not pooled with Track B's synthetic positive-control results. The two tracks differ in environment, methods, estimands and experimental protocols; Track B is used to test whether the evaluation can detect a known delayed-complementarity mechanism, not to reclassify Track A's hypotheses as successful.

## 5. Track B v4: designed positive-control benchmark and methods

### 5.1 Single-project complementary diagnostic chain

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

### 5.2 Multi-project shared-budget allocation

Four independent projects have known stakes `(1.0, 1.1, 0.9, 1.2)`. A shared budget of ten query units first purchases one screen per project, leaving six diagnostic units. A project must receive both diagnostic queries to improve terminal parity accuracy. Partial diagnostic pairs do not improve terminal accuracy.

The originally registered equal-share rule allocates diagnostic units `[2,2,1,1]`, with deterministic remainder to the lowest project identifiers, completing two projects. The dynamic allocator selects three projects using a score that blends prior expected marginal value and screen-conditioned posterior marginal value with the development-selected weight `w=0.5`. The pair-aware fixed-prior comparator also selects three complete projects but uses only the fixed prior/stake ranking, with no screen information; because all prior project qualities are identical, this deterministically selects the three highest-stake projects. This comparator is now the principal fixed reference in the revised benchmark framing, but its comparison is post hoc and exploratory. The oracle ranks by latent quality and is a privileged upper-bound diagnostic only.

The public controller receives project stakes and screen observations, not the latent quality labels. The evaluator retains latent labels for reward scoring. All paired comparisons use shared root states and screen observations.

### 5.3 Adaptive stopping

At the registered query cost of 0.03 per unit, the stopping rule screens first, then completes both diagnostics only if posterior expected incremental terminal value exceeds twice the query cost. It is compared with the best fixed query budget among 0, 1, 2 or 3 query units. Net utility is terminal reward less query costs.

The rule does not include a pre-screen decision to skip the screen. That limitation is important at higher query prices and is examined only in post-confirmatory cost sensitivity analysis.

### 5.4 Baselines and restricted scope

The included G4 comparator set is B1, exact depth-d expectimax, fixed-prior allocation, equal split, posterior-conditioned dynamic allocation and an oracle diagnostic. A correction audit found that the original depth-3 tuning/held-out evaluator used latent quality rather than the observed screen; the original depth-3 figures are therefore not used. A corrected development-only G4 run used 16 fresh tuning roots and 16 disjoint held-out roots. It selected depth 3 and `w=0.5`; corrected held-out means were 0.50000 (depth 1), 0.50000 (depth 2), 0.74020 (depth 3), 0.70087 (fixed prior), 0.58939 (equal split), and 0.74587 (dynamic). This remains a restricted fidelity/tuning audit, not a confirmatory superiority claim.

Faithful BMPS and dynamic VOC implementations, canonical IDS and independent BAMCP are excluded. No proxy is labelled as one of these methods. Consequently, this benchmark paper makes no superiority claim over them.

## 6. Preregistration and execution

### 6.1 Post-execution evaluator audit and corrected replication

A source-to-output audit identified an information-access mismatch in the original G1 and H2 evaluators: both generated a latent quality class but then used that hidden class directly to calculate policy reward. The policy interface is restricted to the noisy screen, so its value must be computed from `P(Z=high | screen)`. The original G4 depth-3 tuning/held-out evaluator had the same mismatch. The original G1, H2 and G4 affected estimates are not valid evidence for public-observation policy performance and are not used in the corrected results below. Their files are preserved unchanged for auditability.

Before generating a new seed family, we wrote a correction addendum and a separate prospective replication protocol. The corrected implementation independently reimplemented the posterior, finite-horizon Bellman value, adaptive stopping, allocator, reward estimands and statistical summaries without importing the frozen experiment evaluators or analysis script. New seeds were generated from OS-backed entropy. The corrected raw outcomes reproduced byte-for-byte in a separate clean-room directory. This is an internal independent-implementation replication, not an independent replication by an unaffiliated research group. It is explicitly distinguished from the original frozen confirmatory execution.


The preregistration and seed allocation were frozen before confirmatory execution. The registered sample sizes were 64 primary roots for G1, G3, H2 and the paired H3/H4 family, plus seven reserve roots per group; G2 used 100 independent replications at `M=2048`, plus eleven reserve replications. The total manifest contained 395 entries: 356 primary roots and 39 reserves.

A clean-room audit verified all 45 hash-bound freeze inputs, the exact frozen file set, the confirmatory seed audit and the development-only dry run. The confirmatory run used a separate mutable execution ledger so that the frozen snapshot remained immutable. Roots were consumed in deterministic chunks of eight. The run consumed each of the 356 primary roots once, used no reserve roots, retired no roots, and wrote checkpoints for all five groups. A post-run audit verified the exact primary root IDs and seed values against the manifest, no duplicate root consumption, unchanged frozen ledger, and unchanged freeze hashes.

The primary family was H2/H3/H4 with one-sided familywise alpha 0.05 and Holm step-down correction. The G5 power-planning calculation used conservative one-sided Bonferroni alpha 0.05/3. All original exploratory analyses were run after the original v4 outcomes and use disjoint fresh seed families. The corrected replication uses a separate protocol and seed manifest generated after the evaluator audit; its results are not retroactively labelled as part of the original preregistered analysis.

## 7. Corrected replication results

### 7.1 G1: multi-step necessity

Across 64 fresh roots, the corrected finite-horizon Bellman value conditioned on the observed screen improved expected normalized reward over B1 and depth-2 by 0.21995. The paired root bootstrap 95% interval was `[0.16595, 0.27395]` (paired SD 0.21675). The registered improvement margin was 0.02; the lower interval endpoint exceeded zero, and the one-sided paired t-test against the 0.02 margin gave `t(63)=7.380`, `p=2.17×10⁻¹⁰`. The exact binomial sensitivity interval, obtained by transforming the Clopper–Pearson interval for the observed positive-screen frequency, was `[0.16599, 0.27585]`, consistent with the paired bootstrap interval. Both comparisons are numerically identical because both shallow baselines remain at chance under the parity construction. G1 passes in the corrected internal replication.

[Figure 1: `figures/fig1_g1_multistep_effect.png`]

### 7.2 G2: estimator calibration

The calibration used 100 independent replications with 2,048 episodes per replication. Every upper 95% RMSE bound was below the registered 0.025 threshold, and maximum absolute decomposition closure error was zero.

| Quantity | Exact target | RMSE | Upper 95% RMSE bound |
|---|---:|---:|---:|
| `V_BA` | 0.74020 | 0.00888 | 0.00987 |
| `EVPI` | 0.25980 | 0.00888 | 0.00985 |
| `R_comp(B1)` | 0.24020 | 0.01301 | 0.01428 |
| `R_total(B1)` | 0.50000 | 0.01081 | 0.01204 |

G2 passed for these exact small-instance targets. This does not establish calibration on large or externally grounded environments.

[Figure 2: `figures/fig2_g2_calibration.png`]

### 7.3 G3: oracle headroom

Across 64 fresh paired roots, the latent-quality oracle improved macro-normalized return over equal split by 0.10827 (paired SD 0.07732; 95% bootstrap interval `[0.09005, 0.12702]`). This exceeds the 0.01 margin. G3 passes as an oracle headroom diagnostic only. It does not establish that a deployable method can attain oracle performance.

### 7.4 H2: adaptive stopping

The corrected adaptive policy achieved a mean net-utility advantage of 0.02070 over the ex-ante best fixed budget (fixed-three), with a paired 95% interval `[0.01622, 0.02517]` across 64 fresh roots. It used 1.84375 query units per root on average compared with three for fixed-three. The one-sided test against the non-inferiority null of −0.02 gave `t(63)=18.270`, `p=3.63×10⁻²⁷`; the Holm-adjusted p-value was `1.09×10⁻²⁶`. An exact binomial sensitivity interval based on the negative-screen frequency was `[0.01604, 0.02508]`, consistent with the paired bootstrap interval. H2 passes in the corrected internal replication.

### 7.5 H3 and H4: posterior-conditioned allocation

The original preregistered H3/H4 contrast against equal-share remains reported for protocol transparency: dynamic allocation exceeded `[2,2,1,1]` by 0.09238 normalized return (paired SD 0.07025; 95% bootstrap interval `[0.07559,0.10916]`, `n=64`). Because that comparator completes only two whole diagnostic pairs, it is not the principal fixed reference in this revised paper. We instead foreground the pair-aware fixed-prior allocator, which completes the three highest-stake projects using no screen information and applies the same fixed rule to every root. On the same corrected 64-root data, dynamic minus pair-aware fixed-prior was +0.03018 (paired SD 0.04764; 95% percentile bootstrap interval `[0.01893,0.04178]`; one-sided paired t-test `t(63)=5.068`, `p=1.89×10⁻⁶`). This is an exploratory reanalysis: the pair-aware contrast was not preregistered as the primary comparison, so its p-value and interval are descriptive and do not convert it into confirmatory evidence. The [2,2,1,1] result is retained only as a secondary diagnostic. The one-sided test for the original registered contrast gave `t(63)=10.519`, `p=8.37×10⁻¹⁶`; the Holm-adjusted p-value was `1.67×10⁻¹⁵`. H3 passes in the corrected internal replication. As a secondary, non-preregistered comparator audit, dynamic allocation exceeded fixed-prior allocation by 0.03018 (95% bootstrap interval `[0.01893,0.04178]`); this is exploratory and not part of the primary family.

H4 uses the same registered outcome estimand as H3 and adds an end-to-end p95 latency requirement. It is therefore not an independent replication of the allocation reward effect. In the corrected paired timing benchmark, which ran 5,000 episodes per method and included root creation, controller/allocator work, diagnostic state transitions and terminal scoring, dynamic allocation had p95 latency 0.13388 ms and equal split 0.13919 ms. No measured episode exceeded 10 ms. Both methods were below the registered cap. H4 passes its combined outcome-and-runtime criterion in this internal timing environment.

The adaptive stopping timing diagnostic had p95 latency 0.005879 ms versus 0.005528 ms for fixed-3; H2 did not assert that adaptive stopping was faster.

[Figure 3: `figures/fig3_g5_primary_effects.png`]  
[Figure 4: `figures/fig4_h4_runtime.png`]

### 7.6 G4 and G6 closeout

The corrected development-only G4 run passed the restricted comparator-fidelity and tuning/held-out separation checks: 16 tuning roots and 16 disjoint held-out roots; selected depth 3 and signal weight 0.5. The corrected held-out means are reported in Section 4. The excluded literature methods remain outside the evidence base. G6 passed for the original frozen v4 package as a technical freeze and post-run integrity audit: 395 registered entries, 356 primary roots consumed once, 39 reserve roots unused, zero retired roots, and all file/hash/seed-ledger checks passed. The corrected replication used a separate 5,356-seed family plus 32 corrected G4 seeds; an audit across 2,031 historical JSON files found zero seed overlap. G6 is an integrity result, not an outcome hypothesis.

## 8. Exploratory robustness and ablations

All results in this section were generated after confirmatory execution using fresh, disjoint seeds. They do not change the confirmatory decisions.

### 8.1 Screen-model misspecification and fixed-prior comparison

With 2,000 fresh roots at each true screen sensitivity in `{0.60,0.75,0.90,0.95,0.99}`, the dynamic policy continued to assume 0.95. Its advantage over the fixed-prior allocator ranged from +0.00631 (95% interval `[0.00405,0.00863]`) at true sensitivity 0.60 to +0.04203 (`[0.03983,0.04431]`) at 0.99. Its advantage over the preregistered round-robin equal split ranged from +0.07603 to +0.11073. It also exceeded a rotating pair-complete reference that completed three projects and omitted one in a root-independent rotation; that reference is not optimized or information-aware.

The size of the comparison against round-robin equal split is influenced by the indivisible pair structure. Its `[2,2,1,1]` allocation completes only two projects; the two single-diagnostic projects receive no terminal parity improvement. The pair-aware fixed-prior comparison is therefore the principal fixed reference in this revised benchmark framing. The fixed-prior comparison is an exploratory signal-conditioned benchmark contrast, not a preregistered superiority test.

[Figure 5: `figures/fig5_allocator_sensitivity.png`]

### 8.2 Signal-weight ablation

The corrected paired v3 analysis reused the same 2,000 independently generated four-project roots for weights 0, 0.25, 0.5, 0.75 and 1. Mean normalized return was 0.68596 at zero weight and 0.72827 for every positive weight. The paired differences for 0.25, 0.75 and 1 versus the frozen 0.5 setting were exactly zero on these roots. The result indicates that, for this task, any positive blend weight selected the same project ranking. It does not identify 0.5 as uniquely optimal; the hyperparameter is effectively a zero-versus-positive switch over this grid.

[Figure 7: `figures/fig7_signal_weight_ablation.png`]

### 8.3 Query-price sensitivity of the stopping rule

The corrected paired v3 analysis used 2,000 common H2 roots across costs 0.01, 0.03, 0.06, 0.10 and 0.15. At 0.03 the adaptive rule exceeded the best fixed budget by 0.01748; at 0.06 by 0.04874; at 0.10 by 0.02366. At 0.01 both policies chose three queries and had equal net utility. At 0.15, the best fixed policy chose zero queries while the adaptive policy still spent 1.958 queries on average, producing a disadvantage of −0.07424 (95% interval `[-0.07890,-0.06962]`). This exposes the absence of a pre-screen skip decision in the frozen method. It does not retroactively change H2 at the registered cost 0.03.

[Figure 6: `figures/fig6_stopping_cost_sensitivity.png`]

### 8.4 Exploratory correction and quarantine

An initial paired ablation v2 reused one quality label and one screen observation across all four projects within each root. This construction error invalidated that analysis. Its output and seed manifest are retained in the release under `quarantine/`, with a correction note. The corrected v3 analysis uses independent project-level quality and screen draws within each root and is the only paired weight/cost ablation reported here.

## 9. Discussion

### 9.1 What the positive results establish

Track A provides the preregistered null result: all five registered hypotheses failed, and its CRR-based allocation claim was not supported. Track B v4 is a deliberately designed positive-control benchmark. Its corrected internal replication detects the intended delayed-complementarity effect, recovers exact small-instance targets to the registered tolerance, and reports an adaptive-stopping effect in the constructed environment. For allocation, the revised paper foregrounds the pair-aware fixed-prior reference; the dynamic-minus-fixed-prior contrast is exploratory because it was not preregistered as primary. The registered equal-share contrast and timing criterion remain in the record but are not used to imply general superiority.

These results are a proof-of-mechanism for this synthetic structure. They are not evidence that the same effect size will occur in other domains, that the allocation rule is universally optimal, or that the framework outperforms existing literature methods.

### 9.2 Baseline interpretation matters

The [2,2,1,1] comparator is retained because it was preregistered, but it completes only two whole diagnostic pairs and is structurally disadvantaged by indivisible tasks. The pair-aware fixed-prior comparator completes three whole projects without using screen information and is therefore the principal fixed reference in this revised benchmark framing. The dynamic-minus-fixed-prior contrast is +0.03018 on the existing 64 roots, but it is post-hoc exploratory. A future confirmatory study must freeze this baseline and its analysis before generating new roots.

H3 and H4 use the same reward estimand; H4 adds a wall-clock constraint. Their identical effect estimate is by design and should not be described as two independent replications. The Holm family was applied as preregistered, but a future protocol should avoid counting duplicate estimands as if they were separate scientific replications.

### 9.3 Relation to Track A

Track A's five registered primary hypotheses failed. In particular, its CRR predictor did not show the registered positive rank correlation, THINK did not meet non-inferiority, the global allocator lost to equal split at several tested budgets, and PROBE did not beat its registered alternatives. Track A also found that one-step posterior-mean action values could be computed exactly, exposing a testbed mismatch for rollout-based decision-making. The v4 redesign addresses one part of that criticism by deliberately constructing a delayed-complementarity task. It does not repair Track A's historical failures, validate CRR, or establish the Track A decomposition-guided controllers. The two tracks should remain separate empirical studies.

### 9.4 Literature and scope boundary

The results are not compared against faithful implementations of BMPS, dynamic VOC, canonical IDS or independent BAMCP. Their omission is explicitly disclosed in the restricted G4 scope. As a result, no superiority statement relative to these methods is supported. A more comprehensive next study would implement them from original sources, match their intended objective functions, and compare under both equal query and equal wall-clock budgets.

## 10. Limitations and future work

1. **No external testbed.** Track B is a synthetic positive-control benchmark; no external application testbed was run, so generalization is unknown.\n2. **Synthetic construction.** The XOR/parity reward and complementary diagnostic chain are intentionally structured to create non-myopic value. External validity is unknown.
3. **Discrete pair complementarity.** Partial pairs have zero reward, making an unbalanced equal-share rule weak. The pair-aware fixed-prior policy is now the principal fixed reference; future work should preregister it before data generation and tune any additional non-adaptive policy only on independent development data.
4. **Oracle interpretation.** G3's latent-quality oracle is privileged and cannot be deployed; it measures headroom only.
5. **Comparator coverage.** BMPS, dynamic VOC, canonical IDS and independent BAMCP are excluded; no claims are made against them.
6. **Estimator scope.** G2 calibrates on exact small-instance targets, not large or misspecified environments.
7. **Stopping limitation.** The frozen stopping policy cannot skip screening; high query prices expose this weakness.
8. **Weight identifiability.** All positive weights induced the same ranking in the tested roots. The continuous value `w=0.5` is not identified as uniquely optimal.
9. **H3/H4 dependence.** H4 reuses the H3 outcome estimand with an additional timing gate, so it is not an independent replication.
10. **Statistical scope.** Confirmatory inference concerns the registered synthetic roots and family only; the exploratory sweeps do not carry the same confirmatory status.
11. **Human review and release.** Independent domain-expert review, venue requirements, final author approvals, institutional AI-use policy, IP permissions and public-release rights remain pending.

A prospective follow-up should preregister the pair-aware fixed-prior baseline as the primary fixed comparator, add a non-adaptive allocation tuned only on independent development data, and include faithful literature comparators where objectives are compatible. It should add a pre-screen stopping decision, vary diagnostic complementarity, include non-parity reward structures, and evaluate at equal query and equal end-to-end compute. An external application benchmark should be selected before claiming practical generality.

## 11. Conclusion

The original v4 execution record is preserved, but its G1 and H2 outcome evaluators and G4 depth-3 evaluator used latent quality in place of the public screen and are not valid for public-observation policy inference. A corrected internal replication, based on a separately specified protocol and fresh disjoint seeds, passes the corrected G1, G2, G3, H2, H3 and H4 numerical criteria; corrected G4 passes its restricted development-only fidelity/tuning checks. The original G6 freeze and execution-ledger integrity checks pass. This is not an external-lab replication, and an unaffiliated expert review remains necessary. The corrected experiment supports a multi-step computation effect and positive adaptive stopping and posterior-conditioned allocation effects in the designed parity environment. Exploratory analyses show that the allocation gain is smaller against a fixed-prior policy than against round-robin equal split, that the stopping rule fails at sufficiently high query prices, and that the chosen score blend is not continuously identified. These boundaries matter as much as the positive results. AETHER v4 is a reproducible synthetic proof-of-mechanism, not yet evidence of real-world generalization or superiority over established metareasoning algorithms.

## Declarations

- **Authors and affiliations:** [To be completed by the authors.]
- **Contributions:** [To be completed; do not infer authorship from tool usage.]
- **Funding:** [To be completed.]
- **Conflicts of interest:** [To be completed.]
- **Tool-use disclosure:** [Authors must review the selected venue's current policy and make any required disclosure; do not omit a required declaration.]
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
| G1 | Pass (corrected internal replication); original evaluator invalid | Corrected prospective replication | Complementary parity chain only |
| G2 | Pass | Corrected internal replication calibration | Exact small-instance targets only |
| G3 | Pass | Corrected internal replication diagnostic | Privileged latent-quality oracle only |
| G4 | Pass (corrected) | Development/tuning parity | Original depth-3 evaluation invalid; restricted comparator set |
| G5/H2 | Pass (corrected); original evaluator invalid | Corrected internal replication | Cost 0.03; fixed-three best ex ante |
| G5/H3 | Pass | Corrected internal replication | Equal-share comparator as preregistered; fixed-prior secondary check |
| G5/H4 | Pass | Corrected internal replication + timing | Same reward estimand as H3 plus p95 time cap |
| G6 | Pass | Integrity/freeze and post-run audit | 356 primary consumed, 39 reserves unused |

## Appendix B. Execution and analysis reproducibility

The original frozen v4 execution was performed in deterministic chunks of eight roots using a separate mutable ledger; its raw outputs and integrity report remain under `historical/TrackB_release_v4/execution/`. Those historical artifacts are not overwritten. The corrected replication is reproduced with `run_independent_replication.py` and the seed manifest in this folder. It computes paired root-level percentile bootstrap intervals (10,000 resamples), one-sided paired t-tests and Holm-adjusted p-values for H2/H3/H4. `run_corrected_g4.py` independently reruns the corrected 16/16 development tuning audit. The raw corrected outcomes are in `results/`; a separate clean-room copy reproduced all five raw outcome JSON files byte-for-byte. The original v4 freeze verifier and 16 frozen-source tests also pass.

```bash
# From the extracted frozen project directory:
PYTHONPATH=src python scripts/verify_freeze_v4.py
PYTHONPATH=src python -m pytest -q -p no:cacheprovider tests

# From the companion execution directory:
python run_independent_replication.py
python run_corrected_g4.py
pytest -q test_independent_audit.py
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
