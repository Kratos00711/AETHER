# AETHER Track B — Master Plan v1

**Status:** planning document, 30 November 2026. Nothing in this plan has been executed.
**Relationship to earlier work:** Track B is a *new* study. It builds on P0–P11 and Track A v3 but never modifies them. All P0–P11 results, seed families, and the P9 ledger stay read-only.
**Working goal:** test, in a setting where computation is genuinely necessary, whether a decomposition-guided rule decides *where to spend computation* better than named baselines.

---

## 0. Read this first: what "aim for positive results" can and cannot mean

A positive result is easier to publish than a negative one, but a paper is only worth anything if its claims are true. No plan can guarantee that a hypothesis comes out positive, and any plan that claims to is a plan for p-hacking. Track A's five failed gates show why: the testbed made the thing being tested pointless, and no amount of effort afterwards could fix that.

What this plan does instead is **maximize the chance that a real effect, if it exists, is detected, and make every outcome informative**:

1. **Fix what made Track A fail by design.** Gates before any confirmatory spending check that (a) computation is necessary in the testbed, and (b) there is headroom for allocation to help. If either gate fails, we redesign. We do not run the confirmatory study.
2. **Tune freely on development seeds, freeze, then test once.** All method development happens on development seeds. Nothing is tuned on confirmatory seeds. This is the legitimate way to give the method its best shot.
3. **Pre-register direction and margins.** Every sign, margin, and test is fixed before the confirmatory run, using variance estimates from development data.
4. **Pre-agree what each outcome means.** A positive, mixed, or negative result each maps to a publishable paper (Section 14). A negative result on a validated testbed is a stronger paper than Track A.

Things this plan forbids, because they would invalidate the work:
- Changing hypotheses, margins, baselines, or metrics after seeing confirmatory data.
- Dropping a failed hypothesis from the paper.
- Re-running the confirmatory study with new seeds until one comes out positive.
- Reporting exploratory analyses as confirmatory.
- Tuning baselines less carefully than the proposed method.

---

## 1. Lessons from Track A that drive the design

| Track A finding | Consequence for Track B |
|---|---|
| F1: one-step rollouts estimate an exactly computable posterior-mean value, so R_comp is pure Monte Carlo noise and exact greedy (B1) has zero regret at zero simulations | **Necessity gate** (Section 4). The testbed must make exact greedy and shallow expectimax lose to simulation-based planning by a pre-set margin. B1 is a mandatory baseline in every experiment. |
| H5 was registered with the wrong sign, and CRR is degenerate (12.5% exactly 0, 3.3% exactly 1) | Allocate on the pair (R_comp, EVPI), not on CRR. Pre-register the sign of every correlation, or use sign-agnostic or partial-rank statistics. Define the 0/0 case as NA. |
| H1 failed because the tolerance of 0.01 needed about M ≈ 200 or more samples but the grid stopped at 64 | Choose the tolerance from the observed 1/√M rate and use variance reduction or an exact/quadrature oracle. |
| Global allocator multiplied KG by CRR, starving agents (Jain fairness 0.74–0.85 versus about 0.98 for equal split), and call latency dominated the wall-clock study | New allocation index, minimum-share floor, vectorized implementation, and **end-to-end** timing. |
| E3 needed two amendments after a runtime limit; seeds were retired | Benchmark runtime on development seeds before freezing. Chunked, checkpointed runner with an interruption rule written into the preregistration (Section 11). |
| Smoke-test configs inherited candidate confirmatory seeds, forcing retirement of 20 roots | Smoke-test configs must never contain confirmatory seed roots. Enforce this with a unit test. |
| Proposition 1 requires computation randomness ξ to be independent of θ given data D; posterior-sampling planners can violate that | Track B planners draw θ and use the draw to choose actions, so a **generalized decomposition must be derived and reviewed in Phase B0** before any experiment. |
| BMPS, dynamic VOC, canonical IDS, and an independent BAMCP implementation were missing | Required baselines (Section 7). |
| PROBE (H4), BOCPD (0 detections), the heap allocator in its old form, and the Unity demo were dead ends | Out of scope. See Section 2. |

---

## 2. Scope

**In scope (the two claims, as recommended in the Track A review):**

- **Claim 1 — Decomposition validity.** In a testbed where computation is necessary, the operational split of regret into an information component (EVPI) and a computation component (R_comp) is estimable with known accuracy and behaves as expected against exact calculations on small instances.
- **Claim 2 — Decision rule value.** A rule that stops and allocates computation using R_comp and EVPI beats named baselines on a pre-registered metric at equal simulations and at equal end-to-end time.

**Out of scope:** PROBE, BOCPD, the old CRR-weighted heap allocator, the Unity demo, and any new claim of novelty or superiority beyond what the data supports.

**Possible but optional:** an external-benchmark replication (Section 5.3) and a forgetting/shift component. Neither is in the confirmatory core unless feasibility gates pass.

---

## 3. Definitions that must be fixed in Phase B0

These are the single most important technical decisions, and they need **independent human review before anything else is built.**

1. **Estimand for R_comp in a multi-step setting.** In Track A, R_comp was defined against the exact posterior-mean Q. With full-trajectory planning there is usually no exact oracle. Two options to decide between (OPEN):
   - (a) R_comp relative to a very-high-budget reference planner under the same posterior, with a calibration ladder on small instances where exact solutions exist (as P6 did for B8 against exact DP).
   - (b) A generalized joint decomposition over (θ, ξ) that remains valid when the action depends on the posterior draw.
2. **EVPI in the new setting.** Specify how per-θ optimal values are obtained (exact on small instances, high-budget reference otherwise) and how estimator bias from an imperfect reference is bounded.
3. **Averaging.** R_comp must average over computation randomness. State this explicitly.
4. **CRR.** Keep it only as a reported diagnostic. Define it as NA when R_comp + EVPI = 0.
5. **Cost model.** Define cost per simulation and per unit of wall-clock time. "Zero simulations" is not "zero cost"; exact evaluation still takes CPU time.

**Deliverable:** a 3–5 page definitions note with proofs or proof sketches, reviewed by a human expert in Bayesian decision theory or metareasoning, logged in the claim chart. No experiments before sign-off.

---

## 4. Gates (go / no-go)

Gates are checked on **development seeds only**. Failing a gate means redesign, not a confirmatory run.

| Gate | Condition | If it fails |
|---|---|---|
| **G0 Definitions** | Section 3 note reviewed and signed off by a human expert | Revise definitions; do not build |
| **G1 Necessity** | A simulation planner beats **both** B1 (exact posterior-mean greedy) **and** depth-d exact expectimax by at least δ_nec in normalized reward on dev seeds, with the paired 95% CI excluding zero. δ_nec is set before the gate is run | Make the testbed harder (longer horizon, richer state, more stochasticity); re-run G1 |
| **G2 Estimator validity** | On small instances with exact answers, R_comp and EVPI estimator error is below the pre-set tolerance at the planned budget, with the error-versus-M curve plotted | Adjust M grid, variance reduction, or tolerance; the tolerance is chosen from the observed rate, not wished for |
| **G3 Headroom** | An **oracle allocator** (given true per-agent marginal values) beats equal split by at least δ_head on dev seeds | No allocation rule can help here. Make agents more heterogeneous or change budget scarcity. Do not proceed to test allocators |
| **G4 Baseline parity** | Every baseline passes a tuning-effort audit (Section 7) and a correctness check against a reference implementation or published behavior | Fix or drop the baseline and disclose |
| **G5 Feasibility** | Dev-seed runtime benchmark shows the full confirmatory design finishes within the available compute without amendments | Reduce design before freezing |
| **G6 Freeze** | Preregistration v2 reviewed and hash-bound; seed manifest created; no confirmatory seed has ever appeared in any config | Fix before freeze |

---

## 5. Testbeds

### 5.1 Primary: a controllable multi-step family ("Arena-Deep", working name)

A new family that **keeps the controlled, transparent structure of Arena-N and T1 but removes the one-step shortcut.** Proposed properties (OPEN, to be fixed in Phase B1):

- Multi-step episodes with horizon H, with a difficulty ladder, e.g. H ∈ {4, 8, 16, 32} (T1's exact DP reached H = 8 with 24,310 states, so small horizons give exact oracles for calibration).
- Opponent behavior governed by unknown parameters θ with a Dirichlet-style posterior, updated from observed play, as in the existing models.
- State rich enough that exact expectimax at H ≥ H* is infeasible within the time budget, but a generative simulator is available to sample full trajectories.
- Agents that differ in per-decision stakes and in how quickly extra simulation pays off, so the allocation problem has real heterogeneity (needed for G3).
- Asynchronous readiness and deadlines carried over from Arena-N if they are needed for the allocation study.

**Calibration ladder.** Small-horizon instances have exact solutions; large-horizon instances do not. Claim 1 is validated on the small ones, and Claim 2 is tested on the large ones where computation is necessary. This is the same logic that made the B8-versus-exact-DP check useful in P6.

### 5.2 Why an internal family first

An internal testbed lets us control difficulty and verify the gates cheaply. Its weakness is that it is synthetic. Track A's results were synthetic only, and a reviewer will ask about external validity, so Section 5.3 exists.

### 5.3 Secondary (optional): external benchmark

microRTS and FightingICE were named in the Track A review as natural candidates. **Whether either is feasible is unverified.** A feasibility check in Phase B4 should answer:
- Can we get a generative simulator with controllable seeds and a forward model?
- Can we define an opponent-model posterior that fits the decomposition?
- Is the engineering cost compatible with the timeline?

If yes, run a small pre-registered replication of the Claim 2 comparison. If no, say so plainly in the paper's limitations. Do not let the external benchmark delay the confirmatory study.

---

## 6. Methods under test

### 6.1 Planner

Full-trajectory Bayes-adaptive planning with root posterior sampling: for each sample m, draw θ(m) from the current posterior, simulate full trajectories under θ(m), and fill a per-θ table of action values (Master Plan §4.3, requirement R4). A unit test must show that this estimator differs from one-step payoff sampling.

### 6.2 Stopping rule (THINK/ACT)

Stop when the expected reduction in R_comp per unit cost falls below the marginal cost of computation, using R_comp and EVPI as **separate signals**. EVPI is retained in the rule because it caps what any amount of extra computation can recover.

### 6.3 Allocation rule

Allocate a shared budget across agents by expected marginal reduction in R_comp per unit cost, with:
- a minimum-share floor (to avoid the starvation seen in Track A),
- optional multi-step lookahead such as KG(*) to avoid undervaluing early samples,
- a vectorized or compiled implementation and lazy heap updates, and
- end-to-end latency reported alongside allocator-call time.

### 6.4 What is deliberately not reused

The CRR-multiplied index, PROBE routing, and BOCPD are not part of Track B methods.

---

## 7. Baselines

Every baseline must be run at **equal simulations** and at **equal end-to-end time**.

| Baseline | Purpose | Notes |
|---|---|---|
| B1 exact posterior-mean greedy | Is search needed at all? | Mandatory; required by the Master Plan and missed in P9 |
| Fixed-budget planner | Is adaptive stopping useful? | Several fixed budgets |
| Equal split allocator | Is global allocation useful? | The Track A winner in E3, so it is the baseline to beat |
| Depth-d exact expectimax | Necessity gate reference | Used in G1 |
| BMPS (Callaway et al. 2018) | Learned metareasoning comparator | Needs a faithful implementation; verify against the paper |
| Dynamic VOC (Sezener & Dayan 2020) | Accounts for future computations | Same |
| Canonical IDS (Russo & Van Roy) | Information-directed comparator | Track A used a one-step version only |
| BAMCP, independent implementation | Bayes-adaptive MCTS comparator | Must not share code with B8 |
| Oracle allocator | Headroom bound (G3) | Uses true marginal values; reference only, not a competitor |

**Tuning-effort audit (G4).** Every baseline and the proposed method get the **same documented tuning budget on development seeds** (same number of configurations, same seeds, same metric). The audit is a table in the paper. Weak baselines are the most common way a positive result turns out to be an artifact.

If a baseline cannot be implemented faithfully in the available time, say so and exclude it, rather than running a weakened version under its name.

---

## 8. Hypotheses (draft; finalized only in the preregistration)

Draft only. Final wording, signs, and margins are fixed in `prereg/prereg_v2.md` after Phases B1–B4, using development data.

| ID | Claim | Draft statistic | Direction (fixed before freeze) |
|---|---|---|---|
| **TB-G1** | Necessity: simulation planner > B1 and expectimax on the large-horizon family | Paired reward difference with seed-cluster CI | Positive, margin δ_nec (a gate, not a headline) |
| **TB-H1** | Estimator validity (Claim 1): R_comp and EVPI estimators meet tolerance on exact instances | Normalized RMSE versus M | Below tolerance τ, with τ chosen from dev error rate |
| **TB-H2** | Stopping rule: non-inferior quality with fewer simulations versus the best fixed-budget baseline | One-sided non-inferiority test on normalized regret; paired simulation-count difference | Non-inferior within δ; fewer simulations |
| **TB-H3** | Allocation (Claim 2): global allocator has lower normalized regret than equal split at equal simulations, for N ≥ N_min | Paired difference with Holm correction across N | Allocator better |
| **TB-H4** | End-to-end: TB-H3 holds at equal end-to-end time | Same, equal wall-clock including environment stepping and logging | Allocator better |
| **TB-H5** | Component association (secondary): R_comp and EVPI relate to quality-qualified savings | Partial Spearman with sign pre-registered, or sign-agnostic statistic | Signs fixed; labelled secondary |

**Primary confirmatory set:** TB-H2, TB-H3, TB-H4. TB-H1 and TB-G1 are validity checks. TB-H5 and everything else is secondary or exploratory.

Multiplicity: Holm correction within the primary family. Say in the preregistration which tests are primary.

---

## 9. Metrics and statistics

- **Primary quality metric:** normalized decision regret against the reference (exact on small instances, high-budget elsewhere) and normalized reward for the external benchmark if run.
- **Cost metrics:** simulation count, allocator-call time, and **end-to-end** wall-clock (environment stepping, logging, and planning). Report decisions per second and p95 latency. Do not equate lower "regret per second" with better decisions when fewer decisions were completed.
- **Fairness:** Jain index of simulation service; report minimum share.
- **Inference:** paired seed-cluster bootstrap CIs; non-inferiority margins and practical-significance thresholds set from dev variance and frozen; Holm across primary tests; effect sizes reported, not just p-values.
- **Sample size:** a power analysis on development data, targeting a stated power for the smallest effect worth caring about. Report the calculation in the preregistration.
- **CRN:** common random numbers across methods for paired comparisons, with an on/off ablation reported (as in E1).
- **Reporting rule:** all registered outcomes are reported, passed or failed.

---

## 10. Seeds, provenance, and integrity

Carry over the discipline that held up in P8/P9:

- **New, disjoint seed family** with documented entropy and generation procedure. It must differ from the retired and used families: `2026112901` (retired after smoke tests), `2026112917` (P9 confirmatory), `2026112931` (E3 amendment 2), and any other retired roots in the ledger. Verify against `P9_TEST_SEED_USAGE.json` and `seed_manifest_test.json` before use.
- **Development and confirmatory seeds are generated up front and kept disjoint.**
- **Seed-use ledger:** each experiment is recorded before execution; started or failed runs are never silently replayed.
- **Smoke-test configs use only development seeds,** enforced by an automated test.
- **Hash-binding:** preregistration, seed manifest, configs, and source files hashed and tagged (for example `prereg-freeze-trackB`) before any confirmatory run.
- **Environment:** pin Python and dependency versions with a lock file, as in the existing repository.
- **P0–P11 stay read-only.** Track B lives in a separate directory or branch.

Proposed layout (new, nothing here exists yet):

```
TrackB/
  configs/trackB/          # dev and frozen confirmatory configs
  prereg/prereg_v2.md
  prereg/seed_manifest_trackB_test.json
  src/triage_b/            # new planner, allocator, baselines, testbed
  results/trackB/          # dev/ and confirmatory/ separated
  docs/                    # definitions note, gate reports, claim chart
  paper/
```

---

## 11. Execution design (avoiding E3-style trouble)

- Benchmark runtime on **development seeds** before freezing (gate G5).
- The confirmatory runner is **chunked and checkpointed**: each chunk's seeds are deterministically assigned, outputs are written per chunk, and the ledger records completion.
- **Interruption rule in the preregistration:** if a run is interrupted before any output for a chunk is written or inspected, it resumes with the *same* seeds. Resumption is allowed only if no outcome from the chunk has been seen. If outcomes were seen, seeds are retired and replaced per a pre-written procedure.
- No sample-size changes after the freeze without a documented amendment, retired seeds, and a prominent disclosure.
- Run long jobs in the background with logs, not inside a single time-limited command.

---

## 12. Timeline (about 16 weeks; compute and staffing are OPEN)

| Phase | Weeks | Work | Exit criterion |
|---|---|---|---|
| **B0** Definitions and review | 0–3 | Section 3 note; generalized decomposition or reference-based estimand; seek expert reviewer now | G0 passed |
| **B1** Testbed and necessity | 1–5 | Build Arena-Deep family, calibration ladder, B1 and expectimax baselines | G1 passed on dev seeds |
| **B2** Estimators and oracles | 3–7 | Full-trajectory estimators (R4), variance reduction, exact references on small instances | G2 passed |
| **B3** Method development | 5–11 | Stopping rule, allocator (R7), implement BMPS, dynamic VOC, IDS, BAMCP | G3 passed; methods tuned on dev seeds only |
| **B4** Parity, power, feasibility | 10–12 | Tuning-effort audit, power analysis, runtime benchmark, external benchmark decision | G4, G5 passed |
| **B5** Preregistration and freeze | 12–13 | Write and independently review `prereg_v2.md`; seed manifest; hash-bind; tag | G6 passed |
| **B6** Confirmatory run | 13–14 | One-shot chunked run per Section 11 | Ledger complete |
| **B7** Analysis and writing | 14–16 | Confirmatory then exploratory analysis, figures, manuscript | Draft complete |
| **B8** Review and submission | 16+ | Human review, declarations, venue template | Submission-ready |

Phases overlap. B0 is the critical path because everything depends on the definitions, and expert-review lead time is the likeliest source of delay.

---

## 13. Risks

| Risk | Likelihood | Mitigation |
|---|---|---|
| Necessity gate cannot be passed with a tractable testbed | Medium | Raise horizon, stochasticity, or state richness; fall back to external benchmark |
| Headroom gate fails (agents too similar for allocation to matter) | Medium | Increase heterogeneity; if still no headroom, drop TB-H3/H4 and report why |
| Proposed rule does not beat strong baselines | Real | This is a legitimate outcome. Pre-agreed paper type covers it (Section 14) |
| Baselines implemented unfaithfully (BMPS, dynamic VOC) | Medium | Verify against papers; tuning audit; exclude and disclose rather than weaken |
| Expert reviewer unavailable | Medium | Start outreach in week 0; tell the venue honestly if only AI review occurred |
| Compute budget too small for the design | Unknown | G5 benchmark before freeze; reduce design before freezing, never after |
| Estimand mismatch (reference-based R_comp biased by imperfect reference) | Medium | Calibration ladder; bound reference error; report sensitivity |
| Naming collision (exact TRIAGE name used by a 2026 arXiv paper) | Certain | Use a descriptive title and cite that work |
| Scope creep (re-adding PROBE, BOCPD, the Unity demo) | Medium | Out-of-scope list in Section 2 |

---

## 14. What each outcome becomes

| Outcome | Paper |
|---|---|
| **Primary hypotheses pass** | Positive paper with bounded claims: decomposition validated in a necessity-validated testbed, and a rule that beats named baselines at equal simulations and equal end-to-end time. Still no claim of novelty, state of the art, or generality beyond the tested testbeds. |
| **Mixed (e.g. stopping rule passes, allocation does not)** | Report exactly that. A mixed result with all gates passed is informative and publishable. |
| **Primary hypotheses fail with gates passed** | Negative-results paper, stronger than Track A because the testbed is validated as one where computation matters. |
| **A gate fails and cannot be fixed** | No confirmatory run. Report the gate failure as a methods or negative note, which is itself useful ("a checklist item that exposed a flawed testbed"). |

**Relation to Track A:** publish Track A first as the negative-results paper. Track B then cites it as the reason for the necessity and headroom gates.

---

## 15. Paper outline (Track B)

1. Introduction: the decision problem, the Track A negative result and why it motivates gates
2. Related work: rational metareasoning, BMPS, static and dynamic VOC, KG, IDS, BAMCP, recent allocation work, the other TRIAGE paper
3. Framework: definitions note, estimands, the generalized decomposition
4. Testbeds: Arena-Deep family, calibration ladder, gates and their outcomes
5. Methods and baselines, with the tuning-effort audit
6. Preregistered results (confirmatory)
7. Exploratory analyses (labelled post hoc)
8. Discussion, threats to validity, limitations
9. Conclusion
10. Declarations, references, reproduction appendix

---

## 16. Items only the authors can supply (do not invent)

- Author names, affiliations, and roles
- Funding and conflict-of-interest declarations
- AI-use statement matching the actual workflow and the target venue's policy
- University or IP approval for releasing code and data
- Compute resources and budget
- Expert reviewer(s) and how their comments are logged
- Target venue, template, page limit, deadline, review model

---

## 17. Immediate next actions

1. Decide the estimand question in Section 3 (reference-based R_comp versus generalized decomposition) and draft the definitions note.
2. Identify and contact a human expert reviewer for G0.
3. Verify retired and used seed families against the ledger and generate the new family's procedure (do not generate the confirmatory seeds yet).
4. Sketch two or three candidate Arena-Deep designs and a necessity-gate pilot on development seeds.
5. Check feasibility of the external benchmark in parallel, with a strict time cap.

---

## 18. Open decisions

| # | Decision | Needed by |
|---|---|---|
| 1 | R_comp estimand: reference-based versus generalized joint decomposition | End of week 1 |
| 2 | Primary testbed parameters (horizon ladder, state richness, heterogeneity) | Week 2 |
| 3 | Whether to include the external benchmark | Week 11 |
| 4 | Which baselines are faithfully implementable in time | Week 6 |
| 5 | Margins δ_nec, δ_head, δ, τ | Set from dev data before freeze |
| 6 | Target venue and null-result policy | Before writing (B7) |
| 7 | Compute budget and runtime ceiling | Week 2 |
