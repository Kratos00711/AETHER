# AETHER P0–P6 integration and synchronization audit

**Audit date:** 28 November 2026  
**Project:** AETHER  
**Framework:** TRIAGE — Think, Probe, or Act  
**Authoritative plan:** `source/TRIAGE_Master_Plan_v1.md` (unchanged)

## 1. Source of truth and identity

AETHER is the repository/research-project name. TRIAGE is the decision
framework. The supplied master plan remains byte-identical at
`source/TRIAGE_Master_Plan_v1.md`; all current implementation status is recorded
in this supplement rather than rewriting the dated master-plan snapshot.

The project targets CPython 3.13.5 under the previously owner-authorized
runtime deviation. This audit began with the 1.5.0 integration snapshot in
Section 9; Section 10 records the subsequent 1.6.0 scientific-validation
follow-up. The P0–P5 implementation and historical results are preserved.

## 2. Official phase map

| Phase | Implementation | Interface / evidence boundary |
|---|---|---|
| P0 | Setup, runtime lock, novelty records, preregistration draft, integrity checks | Project governance and reproducibility; external alerts and independent red-team review remain outstanding. |
| P1 | T1 contextual-Dirichlet repeated game and exact Bayes DP | T1 belief state is nine integer response counts; exact finite-horizon DP is the oracle. |
| P2 | Posterior parameters, conditional Q, EVPI, computational regret and CRR | T1 estimators; the one-step conditional Q convention is explicit. H1 still lacks a pre-approved estimator-error tolerance. |
| P3 | Arena-N, B0–B7, prediction-relevance diagnostics | Separate 6-context/5-response model and Arena-N state; not interchangeable with T1 arrays. |
| P4 | Arena-N decomposition-aware THINK router | Uses Arena-N `DirichletOpponentModel`, CRR and KG; functional gate passes, reward superiority not established. |
| P5 | Shared-budget heap allocator and four allocation baselines | Consumes the P4 THINK index; H3 is partially supported, not fully established. |
| P6 | T1 PROBE rule, ESS fallback and B8 BAMCP-style baseline | Uses T1 3-context/3-response posterior and exact T1 DP for regret evaluation. Not yet connected to Arena-N/P5. |

## 3. P6 implementation contract

The public package API is exported from `triage.planners`:

- `probe_decision(config, counts, remaining_decisions, ...)` returns a
  `ProbeDecision` with route `PROBE` or `ACT`, per-action information values,
  immediate costs, ESS diagnostics and fallback counts.
- For a candidate probe action `p` and response `b`, posterior particles are
  reweighted by `theta[p,b]`. If ESS is below `M/4`, fresh particles are drawn
  from the conjugate Dirichlet posterior after observing `b`.
- `H_eff` counts only decisions after the current probe action and is capped by
  that future-decision count. This avoids counting the current decision as a
  reuse opportunity.
- The probe value follows the plan's heuristic:
  `H_eff * max(0, expected EVPI reduction) - immediate action-value cost`.
- `bamcp_action` is B8: posterior-sampling MCTS, holding one sampled opponent
  model fixed per simulated trajectory, updating the observable count-state,
  using a posterior-mean greedy rollout and robust-child root recommendation.
- T1's exact Bayes DP is the benchmark for cumulative episode return/regret.

## 4. Cross-phase contracts and non-integration boundaries

### P1/P2 → P6

P6 consumes the T1 configuration and nine-count posterior from P1/P2. It uses
the shared exact conditional one-step `Q_a(theta)` convention and the T1
posterior-parameter helper. It does not duplicate or reinterpret the T1
posterior update.

### P3/P4/P5 → P6

P3/P4/P5 use Arena-N's six boss-action contexts and five player responses.
P6 currently uses T1's three action-conditioned contexts and three responses.
No T1 posterior array is passed to the Arena-N planner, and no Arena-N model is
silently coerced into T1 shape.

P5's allocator still allocates THINK simulations using the P4 KG/CRR index.
It does not allocate PROBE actions. The current P6 implementation is integrated
as a package module and T1 evaluation, but a full Arena-N
THINK→PROBE→ACT route and P5 multi-agent probe allocation remain open work.
This is an explicit interface boundary, not a completed end-to-end integration.

## 5. P6 experiment and results provenance

- Run ID: `AETHER-P6-DEV-2026-11-28-001`.
- Config: `configs/phase6/probe.yaml`.
- Result: `results/phase6/P6_PROBE_DEVELOPMENT_RESULTS.json`.
- Report: `docs/phase6/P6_PROBE_DEVELOPMENT_REPORT.md`.
- Seed manifest: `results/phase6/P6_DEV_SEED_MANIFEST.json`.
- Result metadata records config SHA-256, seed-manifest SHA-256, source-file
  SHA-256 values and the absence of Git metadata. No commit hash is fabricated.
- 64 development seeds, horizon 6, 512 posterior models per probe decision,
  and 256 B8 simulations per decision.
- Exact T1 Bayes-DP prior value: 0.800887.
- All five PROBE H_eff sensitivity regret intervals include zero; no regret
  superiority is established.
- Probe firing rises across pooled EVPI quartiles (0.244, 0.446, 0.663,
  0.794) and H_eff bands (0.206, 0.762, 0.889). Spearman associations are
  0.426 for EVPI (episode-cluster bootstrap 95% CI [0.398, 0.455]) and 0.704
  for H_eff (95% CI [0.683, 0.727]). These are descriptive decision-level
  diagnostics pooled across sensitivity settings, not an independent
  confirmatory test.
- B8's observed paired regret is 0.625 with bootstrap 95% CI [0.172, 1.047]
  at 256 simulations per decision. The result signals that this compact
  baseline needs stronger budget/implementation validation; it is not evidence
  of PROBE superiority.
- The ESS fallback did not trigger under the uniform prior in the main run.
  A skew-prior unit test verifies that ESS below M/4 triggers conjugate
  resampling.

## 6. Validation added

- Probe route chooses ACT when future reuse is zero or all net probe values are
  non-positive.
- H_eff is capped by future decisions and excludes the current action.
- Importance weights are normalized and ESS is computed for each possible
  response; the low-ESS conjugate-resampling branch is tested.
- T1 count/horizon bounds and malformed inputs are rejected.
- B8 is deterministic for a fixed seed, returns a legal action, and consumes
  exactly its configured number of root simulations.
- P6 config/result/report/seed/source hashes are cross-checked by integration
  tests.
- The development experiment is in CI; it uses development seeds only.

## 7. Scientific limitations and open work

1. PROBE uses exact one-step `Q_a(theta)`, not the multi-step fixed-continuation
   Q from the supporting P3 T1 study. This is a deliberately bounded first
   implementation of the master-plan heuristic.
2. `H_eff` uses a uniform context-frequency proxy of 1/3 with a sensitivity
   multiplier. It is not learned from held-out traces.
3. The P6 regret intervals include zero for every tested PROBE setting. The
   sample is development-only and too small for a confirmatory conclusion.
4. B8 is a compact BAMCP-style baseline. Its rollout policy and simulation
   budget need sensitivity analysis and independent implementation review.
5. No Arena-N PROBE interface or P5 shared-budget PROBE allocation is claimed.
6. No frozen test seeds were used; the preregistration remains unfrozen.
7. Passing tests validates implementation contracts, not novelty or scientific
   superiority.

## 8. Gate assessment

| P6 criterion | Evidence | Assessment |
|---|---|---|
| Probe fires mainly when EVPI and H_eff are high | Positive rank associations and monotone descriptive quartile rates | Supported in this development sample; not confirmatory |
| ESS fallback | Skew-prior test triggers conjugate posterior resampling below M/4 | Engineering test passes; not triggered in the main uniform-prior run |
| B8 baseline | Implemented and run at 256 simulations/decision | Present; quality/budget calibration remains open |
| T1 regret vs exact DP | Paired return differences and bootstrap intervals for ACT, B8 and five PROBE settings | Measured; no PROBE regret improvement established |

**Conclusion:** P0–P6 are synchronized at the source/config/package/report level.
P6's engineering implementation and unit-test gate passes. Its research gate is
partially met: routing diagnostics behave in the intended direction, but regret
benefit is not established and B8 needs further validation. Full
Arena-N/P5 THINK→PROBE→ACT integration is not claimed.

## 9. Integration follow-up — release 1.5.0 (28 November 2026)

This section supersedes the earlier statements in Sections 2, 3, 4, 7 and 8
that Arena-N/P5 PROBE integration was still absent. Historical T1 results and their
interpretations remain unchanged.

### 9.1 Native Arena-N posterior boundary

`src/triage/planners/arena_probe.py` implements PROBE for the Arena-N
six-context/five-response Dirichlet posterior. It computes posterior-sampled
one-step action values from the Arena-N payoff matrix, reweights by the
response likelihood, calculates ESS, and performs conjugate posterior
resampling below the M/4 threshold. It does not accept or reshape T1's 3×3
posterior arrays.

### 9.2 P5 allocator integration

`allocate_global(..., probe_enabled=True)` performs the existing P5 THINK
allocation first, then applies Arena-N PROBE/ACT to each served request. The
feature is opt-in; historical P5 runs and baselines remain unchanged by default.
Hard-deadline misses preserve the cached/greedy fallback and skip PROBE sampling.
The allocation record includes the PROBE route, value, EVPI reduction, H_eff,
minimum ESS, posterior-model draws, and conjugate fallback count.

Posterior-model draws are not P5 rollout simulations. They are explicitly
reported separately; the two cost units must not be treated as a shared or
fully equalised compute budget. End-to-end wall-clock cost accounting remains
open.

### 9.3 B8 sensitivity and evidence boundary

B8 now supports posterior-mean-greedy, random, and epsilon-greedy rollout
policies, and robust-child or max-mean root recommendations. The additional
run `AETHER-P6-EXT-DEV-2026-11-28-001` uses 32 development seeds, T1 horizon 6,
128 posterior models per PROBE decision, three H_eff scales, and a small B8
budget/rollout/root grid. Paired confidence intervals are wide and include
zero. The B8 results show budget sensitivity but do not validate the compact
implementation against an independent BAMCP implementation.

The negative realised mean paired regret in this small sample is compatible
with finite-sample variation in returns; it is not a claim of outperforming the
Bayes-optimal policy in expectation. No frozen test seeds were used.

### 9.4 Integration tests and remaining work

New tests cover native Arena-N posterior dimensions, deterministic routing,
zero-reuse ACT behavior, malformed context-frequency input, allocator routing,
B8 sensitivity options, a single ArenaN tick, and preservation of hard-deadline
fallbacks. The full repository test suite is the release acceptance check.

Still open: multi-episode Arena-N PROBE evaluation, explicit learned/contextual
reuse-frequency estimation, joint wall-clock accounting for THINK and PROBE,
independent B8 implementation validation, larger development sample, and a
frozen confirmatory protocol. The software path is integrated; scientific
benefit is not established.


## 10. P6 scientific validation follow-up — release 1.6.0

This section supersedes the remaining-work statements in Section 9.4 for the
P6 development gate. Historical P6 T1 results and the earlier Arena-N
integration report remain unchanged.

### 10.1 Multi-episode Arena-N and H_eff calibration

Run `AETHER-P6-SCI-DEV-2026-11-28-001` uses 12 separate multi-agent THINK→ACT
calibration sessions and 24 paired Arena-N evaluation sessions across four
synthetic policies. Per-policy context frequencies are estimated from the
separate calibration sessions and supplied through `AgentRequest`; held-out
ACT-arm total-variation distances are 0.041 (aggressive), 0.090 (defensive),
0.086 (reactive-counter), and 0.164 (aggressive-to-evasive shifting).

Paired PROBE−ACT total reward is +16.479 (episode-bootstrap 95% CI
[9.667, 23.126]). Reward/event difference is +0.054 (95% CI [-0.017, 0.122])
and reward/served-decision difference is +0.066 (95% CI [-0.038, 0.164]); both
normalized intervals include zero. No broad Arena-N performance improvement
is claimed.

Arena-N routing associations are episode-clustered: PROBE vs EVPI rho 0.318
[0.283, 0.355]; PROBE vs H_eff rho -0.144 [-0.194, -0.092]; and PROBE vs
H_eff×EVPI-reduction rho 0.846 [0.823, 0.865]. The negative marginal H_eff
association is retained as a scope limitation; the joint information-value
signal is strongly associated with PROBE firing.

### 10.2 Corrected compute accounting

The prior Arena-N counter omitted five of the six posterior contexts sampled
per model batch. This is the corrected six-context draw accounting. Release 1.6.0 corrects `posterior_model_draws` to count all six
contexts for both initial sampling and each conjugate fallback refresh. A
regression test validates the formula. The current PROBE-arm study records
1,365,504 posterior-model draws and 9,560 THINK simulations; ACT records 7,544
THINK simulations. Allocator-call wall-clock is 2.416 s ACT vs 4.732 s PROBE
(about 1.96×). These cost units are reported separately; no equal-total-compute
claim is made. The timing excludes environment stepping and logging.

### 10.3 B8 exact-oracle calibration

B8 is compared with independent exact T1 DP action values over 25 reachable
belief states, three replicates per state, and 256/512/2,048 simulations. At
2,048 simulations, mean root-action regret is 0.0131 (state-cluster 95% CI
[0.0027, 0.0279]); action agreement is 0.600 overall and 0.852 when the exact
action gap exceeds 0.05. This validates a bounded MCTS approximation against
the exact oracle, not independent BAMCP equivalence. External review remains
open.

### 10.4 ESS, deadline and fairness stress

A low-concentration Arena-N posterior stress case triggers 26 ESS fallback
resamples with minimum ESS 15.41 below the threshold 32. Corrected draw
accounting records 20,736 posterior draws. The standard uniform-prior
multi-episode run does not naturally trigger fallback.

An eight-agent overload with one minimum batch per tick over 40 ticks serves
each agent five times under equal urgency/deadline. Unserved agents retain
cached fallback and skip PROBE. `AgentRequest.service_age`,
`ArenaN.last_served_tick`, and `AllocationResult.service_order` make age-based
tie-breaking visible and usable by the environment scheduler; explicit urgency
and deadline priorities remain ahead of age. Allocator-only p95/p99 are
recorded; environment and logging latency are not included.

### 10.5 P6 gate decision

The frozen master-plan P6 gate is met at the development-validation level:
T1 routing behaviour is measured against EVPI/H_eff, the ESS fallback is
exercised, B8 is measured against exact T1 DP, and T1 regret vs exact DP is
reported. All five T1 PROBE sensitivity regret intervals still include zero;
no regret superiority is established. No test seeds were used. The P6 gate
record is `docs/phase6/P6_GATE_DECISION.md`, with full results and provenance in
`results/phase6/P6_SCIENTIFIC_VALIDATION_RESULTS.json` and its seed manifest.

P7 remains unstarted. The P7 readiness handoff now records completed
recommendations and explicit deferrals; it does not change the authoritative
master plan or the P8/P9 test-seed sequence.

## 11. P7 readiness handoff

P7 has not been started. The frozen master plan identifies P7 as Shift
handling. The post-P6 readiness recommendations and entry gate are recorded
in `docs/P7_READINESS_RECOMMENDATIONS.md`; they are recommendations only and
do not alter the master plan or frozen protocol.
