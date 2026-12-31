# AETHER current project status — 28 November 2026

**Project:** AETHER  
**Framework:** TRIAGE — Think, Probe, or Act  
**Authoritative research plan:** `source/TRIAGE_Master_Plan_v1.md` (preserved byte-for-byte)  
**Current software release:** `aether-research` 1.5.0  
**Scope:** P0–P6 implementation and development evidence.

## Why this status supplement exists

The master plan's Section 15 is a dated snapshot from 27 November 2026 stating
that nothing had yet been implemented. That statement was accurate on its
snapshot date, but it is no longer the current project status. The master plan
remains unchanged and authoritative; this supplement records implementation
and development evidence without rewriting its hypotheses or frozen-protocol
rules.

## Phase status and acceptance-gate interpretation

| Phase | Current implementation/evidence | Gate interpretation |
|---|---|---|
| P0 | Setup, environment lock, claim chart, novelty materials, integrity checks | Local artifact/integrity gate passes. Account-based alerts and independent red-team review remain external. No novelty claim. |
| P1 | T1 repeated game and exact Bayes DP | Owner-approved contextual-Dirichlet T1 specification. Top-down and bottom-up solvers agree at H=4, 6 and 8; H=8 enumerates 24,310 states. |
| P2 | Posterior model, rollout table, EVPI, computational regret, CRR diagnostics | Shared CRR edge convention is approved and implemented. H1 still lacks a pre-approved numerical estimator-error tolerance; high-sample EVPI reference is numerical, not analytic. Do not call the full H1 gate formally passed. |
| P3 | Arena-N, B0–B7, initial-state and broader state/trajectory prediction-relevance diagnostics | 96 policy-state cells and 360 paired trajectories were evaluated using an exact synthetic-policy oracle. All 86 cells with different oracle/uniform actions favour the oracle; ten cells are ties. Learned-predictor generalisation and frozen policy/session split remain open. |
| P4 | Decomposition-aware THINK router, both modes, shared CRR convention, exact small-batch KG reference, controlled ablations | Functional/hard-budget gate passes. No superiority over B5/B6 is established. CRR discount and λ trade-offs are better characterized; λ is not frozen. |
| P5 | Shared-budget global heap allocator, four baselines, sustained equal-budget N sweep, separate allocator-time study, precision reanalysis, optional exact-KG path | Engineering gate passes. H3 is partially supported; growth with N is not established and global does not reliably beat local adaptive allocation. Historical P5 used MC32 KG; exact calibration shows material estimator noise. |
| P6 | T1 PROBE, native Arena-N PROBE, ESS fallback, B8, per-policy H_eff calibration, multi-episode Arena-N evaluation, exact-DP B8 calibration and deadline-fairness stress | **Master-plan P6 development gate met.** T1 routing diagnostics are positively associated with EVPI and H_eff; regret vs exact DP is measured with no advantage established. Arena-N routing tracks EVPI and the joint H_eff×EVPI-reduction signal, but its marginal H_eff association is negative. The 24-episode Arena-N total-reward difference favours PROBE, while reward/event and reward/served-decision intervals include zero. PROBE costs about 1.96× allocator wall-clock in this run; no equal-compute superiority claim. B8 is calibrated against exact DP on 25 states but remains approximate and awaits independent review. No test seeds used. |

## P6 development evidence

The P6 run is `AETHER-P6-DEV-2026-11-28-001`, using 64 development seeds,
T1 horizon 6, 512 posterior models per PROBE decision, and 256 BAMCP
simulations per decision. The exact T1 Bayes-DP prior value is 0.800887.

- PROBE firing rate rises from 0.244 in the lowest pooled EVPI quartile to
  0.794 in the highest quartile.
- PROBE firing rate rises from 0.206 in the lowest pooled H_eff band to 0.889
  in the highest band. Spearman associations are 0.426 for EVPI (episode-cluster bootstrap 95% CI
  [0.398, 0.455]) and 0.704 for H_eff (95% CI [0.683, 0.727]). These are
  exploratory, pooled decision-level diagnostics, not independent confirmatory
  tests.
- The paired regret 95% intervals for all five PROBE H_eff settings include
  zero. No regret advantage over exact DP is established.
- B8's measured paired regret at 256 simulations per decision is 0.625, with
  bootstrap 95% CI [0.172, 1.047]. Treat this as a warning about the compact
  BAMCP-style implementation/budget, not as evidence that PROBE is superior.
- Mean importance-sampling ESS is approximately 352/512 in the uniform-prior
  run, so the low-ESS fallback did not trigger there. A skew-prior unit test
  verifies the required ESS < M/4 conjugate-resampling branch.

Full tables and limitations are in `docs/phase6/P6_PROBE_DEVELOPMENT_REPORT.md`;
raw results and seed provenance are in `results/phase6/`.


### Expanded B8 and PROBE sensitivity (development-only)

The follow-up run `AETHER-P6-EXT-DEV-2026-11-28-001` uses 32 additional
development seeds at T1 horizon 6 and 128 posterior models per PROBE decision.
It compares H_eff scales 0.5/1/2 and B8 budgets/rollout/root recommendations.
All paired regret intervals remain wide and include zero. In this small sample,
PROBE's route rate was 0.708 for each tested H_eff scale, and the mean paired
regret was -0.281; this negative realised sample difference is not evidence
that a policy beats the Bayes-optimal DP in expectation. B8's mean paired regret
was 0.719 at 256 simulations and 0.063 at 512 simulations with posterior-mean
rollouts; the corresponding intervals include zero. The 512-simulation
epsilon-greedy and max-mean root variants also have intervals including zero.
This is sensitivity evidence, not a confirmatory B8 calibration.

The native Arena-N PROBE implementation is in
`src/triage/planners/arena_probe.py`. `allocate_global` now has an opt-in
`probe_enabled` path after THINK. It uses Arena-N's own 6×5 posterior, records
posterior-model draws and ESS diagnostics separately, and does not override a
hard-deadline fallback. Unit tests and a single-tick ArenaN integration smoke
test pass. No multi-episode Arena-N benefit is claimed.

## Approved decisions and resulting artifacts

The owner-approved decisions are recorded in `docs/DECISION_RECORD_2026-11-28.md`:

1. **CRR:** preserve raw EVPI; clip only negative finite-sample EVPI for
   operational CRR; reject negative computational regret; flag zero/zero as an
   operational CRR=0 fallback.
2. **KG:** canonical Arena-N estimator is Monte-Carlo posterior-predictive
   one-batch sample-mean expected improvement. Exact enumeration validates
   this finite-batch estimator for batch sizes up to six; no equivalence to
   Gaussian KG or full Bayesian posterior-update KG is claimed.
3. **P5 precision:** retain the original 10%-of-effect relative target as
   unmet at N=4/N=16. Add a secondary absolute target of 0.01 normalized
   regret units for 95% paired CI half-width, with regret normalized by payoff
   range 7. This secondary target passes at all N; N=4 remains inconclusive.
4. **P3/P4:** run broader P3 state/trajectory relevance and controlled P4
   CRR/KG/threshold investigations. Both are complete as development-only
   experiments.
5. **P6 implementation:** follow the frozen master-plan PROBE rule, keep
   `H_eff` capped by the number of future decisions (excluding the current
   probe action), preserve explicit ESS diagnostics, and retain exact-DP and
   B8 comparisons as development evidence. No test-seed result is claimed.

## Important protocol and evidence facts

- The source master plan in `source/` is byte-identical to the supplied master
  plan. Its dated status snapshot is intentionally not rewritten.
- The project name is AETHER; TRIAGE is the framework name.
- The owner-authorized runtime override to CPython 3.13.5 is documented in
  `docs/P0_DEVIATIONS.md`. The dependency lock is version-pinned for Linux
  x86_64, not hash-locked or cross-platform.
- The T1 model is an owner-approved contextual Dirichlet repeated game, not the
  original latent-type formulation.
- P2's one-step estimator benchmark and earlier T1 multi-step/statistical
  calibration work are supporting studies. Official P3 is Arena-N; official P4
  is THINK.
- P5's primary global-vs-equal-split paired development sample sizes are
  N=4: 30, N=16: 30, N=64: 117, N=256: 40. Secondary-baseline paired sample
  sizes are N=4: 30, N=16: 30, N=64: 32, N=256: 40.
- P5's original relative precision target remains unmet at N=4/N=16. The
  secondary absolute CI half-width target passes at all N on existing paired
  intervals. See `results/phase5/P5_PRECISION_REANALYSIS.md`.
- P5 equal-wall-clock comparison measures allocator-call compute time only. It
  excludes environment stepping and logging, and completed calls can overshoot
  the target window.
- P5 development results do not use frozen test seeds. The preregistration
  remains a draft; no confirmatory claim is made.
- P6 now has separate T1 and Arena-N PROBE implementations. The Arena-N
  implementation is opt-in after P5 THINK allocation and uses its native 6×5
  posterior. Release 1.6.0 adds multi-episode Arena-N PROBE evaluation, per-policy H_eff
  calibration, corrected posterior-draw accounting and deadline fairness tests;
  see the current P6 scientific-validation section below.
- T1 P6 retains its capped uniform context-frequency proxy (1/3) for the
  specified T1 study. Arena-N validation now supplies per-policy frequencies
  estimated from separate multi-agent THINK→ACT pilot sessions and reports
  held-out total-variation error; shifting-policy calibration is the weakest.
- The P6 development sample is 64 seeds. Its paired regret intervals are wide
  and include zero for all PROBE settings. Do not interpret negative sample
  regret as proof of outperforming the Bayes-optimal expectation.
- B8 is a compact posterior-sampling MCTS baseline with configurable rollout
  policies and root recommendations. Release 1.6.0 adds exact-DP root-action
  regret calibration over 25 reachable T1 belief states and 256/512/2,048
  simulation budgets. This is oracle calibration, not a second BAMCP
  implementation; independent review remains outstanding.
- Frozen test seeds remain untouched. P6 development-stage gate is met, but no
  confirmatory P6 claim is made.

## P6 scientific validation — release 1.6.0

The additional run is `AETHER-P6-SCI-DEV-2026-11-28-001`. It uses 12 separate
multi-agent THINK→ACT calibration episodes and 24 paired Arena-N evaluation
episodes over aggressive, defensive, reactive-counter and
aggressive-to-evasive shifting policies. All seeds are development-only; the
P8/P9 confirmatory seed set was not accessed.

- **Per-policy H_eff calibration:** pilot-to-held-out ACT-arm context-frequency
total-variation distances are aggressive 0.041, defensive 0.090,
reactive-counter 0.086 and shifting 0.164. The shifting regime is the weakest
calibration case. Frequencies are estimated on separate sessions and passed
per agent; uniform frequency remains the fallback.
- **Arena-N paired comparison:** PROBE−ACT total reward is +16.479 with
  episode-bootstrap 95% CI [9.667, 23.126]. This is a development result under
  the same per-tick THINK budget and deadline, not equal total compute.
  Reward/event difference is +0.054 (95% CI [-0.017, 0.122]) and
  reward/served-decision difference is +0.066 (95% CI [-0.038, 0.164]); both
  include zero. By policy, defensive and shifting-policy differences are
  positive in this sample; aggressive and reactive-counter intervals include
  zero. Do not claim a general Arena-N performance improvement.
- **Compute:** THINK simulations are 7,544 ACT vs 9,560 PROBE; PROBE adds
  1,365,504 posterior-model draws, correctly counting six contexts per draw
  batch. Allocator-call wall-clock is 2.416 s ACT vs 4.732 s PROBE (about
  1.96×). These operations are not collapsed into an arbitrary shared unit;
  equal-total-compute superiority is not established.
- **Routing:** in Arena-N, Spearman(PROBE, EVPI) is 0.318 (episode-cluster
  95% CI [0.283, 0.355]); Spearman(PROBE, H_eff) is -0.144
  ([-0.194, -0.092]); Spearman(PROBE, H_eff×EVPI reduction) is 0.846
  ([0.823, 0.865]). PROBE firing rises from 0.520 in the lowest EVPI quartile
  to 0.928 in the highest. H_eff alone is not monotonic in Arena-N; the joint
  reuse-weighted information value is the stronger routing signal. This
  qualifies, rather than erases, the positive T1 H_eff association.
- **B8:** exact T1 DP action-value calibration covers 25 reachable belief
  states, three replicates each, and 256/512/2,048 simulations. At 2,048
  simulations, mean exact root-action regret is 0.0131 (state-cluster 95% CI
  [0.0027, 0.0279]); action agreement is 0.600 overall and 0.852 when the
  exact best-vs-second-best gap exceeds 0.05. This validates a bounded
  approximation against the exact oracle, not independent BAMCP equivalence.
- **ESS:** a low-concentration stress case triggers 26 conjugate fallback
  resamples; minimum ESS is 15.41 against the 32 threshold. The corrected
  accounting records 20,736 posterior draws. The standard Arena-N run does
  not trigger fallback under its uniform prior.
- **Deadlines/fairness:** an eight-agent, one-batch-per-tick overload over 40
  ticks serves each agent five times; cached fallbacks are preserved and
  PROBE is skipped for unserved agents. The allocator now exposes service
  order and uses waiting age only after urgency/deadline ties. Stress allocator
  p95/p99 are recorded in the P6 report (5.91 ms / 7.30 ms in the stress run);
  they exclude environment stepping and logging.

The original 64-seed T1 P6 development study remains the master-plan gate
reference: probe routing increases across EVPI and H_eff strata; all five
PROBE regret confidence intervals include zero. The 32-seed T1 extension also
remains development-only and inconclusive. Taken together, P6's specified
development gate is met: routing behaviour was measured, ESS fallback was
exercised, B8 was compared to the exact T1 oracle, and T1 regret was measured.
This is not confirmatory evidence or proof of superiority.

Full raw records, seed provenance, and methods are in
`results/phase6/P6_SCIENTIFIC_VALIDATION_RESULTS.json`,
`results/phase6/P6_SCIENTIFIC_VALIDATION_SEED_MANIFEST.json`, and
`docs/phase6/P6_SCIENTIFIC_VALIDATION_REPORT.md`. The phase gate decision is in
`docs/phase6/P6_GATE_DECISION.md`.

## Remaining research gates

1. Specify and approve a numerical estimator-error tolerance before claiming
   P2 H1 passed.
2. Complete learned-predictor generalisation and freeze policy/session splits
   before confirmatory P3 evaluation.
3. P4 reward superiority over B5/B6 is not established; λ is not frozen.
4. P5 H3's benefit-growth-with-N clause is not established; global allocation
   does not reliably beat per-agent adaptive allocation.
5. B8 exact-DP state-grid calibration is complete for development; independent
   BAMCP code review or a second reference implementation remains external and
   is required before treating B8 as a decisive comparator.
6. P6 Arena-N multi-episode evaluation, per-policy H_eff calibration, posterior
   draw accounting, paired seeds and deadline-overload stress are complete as
   development studies. Equal-total-compute comparison and end-to-end
   environment-plus-logging latency remain open.
7. P6 confirmatory testing remains sequenced with the master plan's P8 freeze/P9
   experiments. No frozen test seeds were accessed.
8. Complete independent novelty review and red-team review; no first/novel/
   SOTA claim is made.

## Explicit non-claims

- No claim of novelty, firstness, or state of the art.
- No claim that a learned opponent predictor generalises to unseen real
  opponents.
- No claim that P4 outperforms B5/B6.
- No claim that P5 is superior to per-agent adaptive allocation.
- No claim that H3's benefit-growth-with-N clause is established.
- No claim that T1 PROBE improves regret over exact DP or that it beats BAMCP.
- No equal-total-compute superiority claim for Arena-N PROBE; posterior-model
  draws add measurable overhead.
- Arena-N reward/event and reward/served-decision confidence intervals include
  zero; no general performance-improvement claim is made.
- No generalisation claim beyond the synthetic Arena-N policy set or confirmatory
  test-seed result.


## P7 readiness

The frozen master plan defines P7 as Shift handling. P7 implementation has not
started. The post-P6 readiness recommendations are updated in
`docs/P7_READINESS_RECOMMENDATIONS.md`. Multi-episode evaluation, per-policy
H_eff calibration, transparent resource accounting and deadline overload
stress have been completed on development seeds. Independent B8 review and
confirmatory protocol freeze remain explicit external/P8-P9 dependencies. P7
implementation has not started; no test seeds have been used.
