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
