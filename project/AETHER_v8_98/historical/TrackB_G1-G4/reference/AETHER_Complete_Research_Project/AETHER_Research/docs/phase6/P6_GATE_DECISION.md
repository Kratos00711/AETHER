# P6 gate decision — AETHER 1.6.0

**Project:** AETHER  
**Framework:** TRIAGE — Think, Probe, or Act  
**Date:** 28 November 2026  
**Phase:** P6 PROBE  
**Evidence status:** Development-only; no P8/P9 test seeds accessed

## Decision

**The P6 gate in the authoritative master plan is met at the development-validation level.**
This means the specified PROBE routing behaviour has been measured, the ESS
fallback has been exercised, B8 has been compared with the exact T1 oracle,
and T1 regret against exact Bayes-optimal DP has been measured.

It does **not** mean that PROBE is proven to improve regret, that B8 is a fully
validated BAMCP implementation, that Arena-N results generalise to real games,
or that a confirmatory test-seed study has been completed. Those claims remain
out of scope for this gate and are explicitly deferred.

## Acceptance criteria from the frozen master plan

| Master-plan criterion | Evidence | Decision |
|---|---|---|
| Probe fires mainly when EVPI and H_eff are high | T1: Spearman(PROBE, EVPI)=0.426, episode-cluster 95% CI [0.398, 0.455]; Spearman(PROBE, H_eff)=0.704 [0.683, 0.727]. Probe rate increases from 0.244 to 0.794 across EVPI quartiles and from 0.206 to 0.889 across H_eff bands. | **Met on T1 development data**, with pooled sensitivity quartiles treated as descriptive. |
| ESS diagnostics and low-ESS conjugate fallback | Arena-N low-concentration stress: 26 fallback resamples, minimum ESS 15.41 vs threshold 32, and 20,736 correctly counted posterior draws. Regression test checks six contexts per sample batch. | **Met.** Standard uniform-prior episode run did not naturally trigger fallback; stress case did. |
| B8 BAMCP-style baseline present and evaluated | B8 is run in the original T1 development experiment and calibrated against exact DP on 25 reachable belief states, three replicates per state, at 256/512/2,048 simulations. At 2,048: mean exact root-action regret 0.0131, state-cluster 95% CI [0.0027, 0.0279]; action agreement 0.852 when exact action gap >0.05. | **Met as a bounded baseline.** No independent BAMCP implementation or external researcher review is claimed. |
| T1 regret vs exact Bayes-optimal DP measured | 64-seed T1 run plus 32-seed sensitivity. All five H_eff sensitivity paired regret intervals include zero; the development evidence does not establish a regret improvement. | **Met as a measurement requirement; no superiority established.** |

## Additional cross-phase validation

### Arena-N multi-episode evaluation

Run `AETHER-P6-SCI-DEV-2026-11-28-001` uses 12 separate multi-agent
THINK→ACT pilot sessions for per-policy context-frequency calibration and 24
paired evaluation sessions with four policy types.

- Paired PROBE−ACT total reward: +16.479; episode-bootstrap 95% CI
  [9.667, 23.126].
- Paired reward/event difference: +0.054; 95% CI [-0.017, 0.122].
- Paired reward/served-decision difference: +0.066; 95% CI [-0.038, 0.164].
- The latter two intervals include zero. The positive total-reward difference
  must not be interpreted as a general PROBE performance improvement because
  the action policy changes the number and timing of served decisions.
- Per-policy pilot-to-held-out action-frequency total-variation distances:
  aggressive 0.041, defensive 0.090, reactive-counter 0.086, shifting 0.164.
- Arena-N routing Spearman correlations: PROBE vs EVPI 0.318 [0.283, 0.355];
  PROBE vs H_eff -0.144 [-0.194, -0.092]; PROBE vs H_eff×EVPI-reduction
  0.846 [0.823, 0.865]. H_eff alone is not monotonic in this Arena-N sample;
  the joint information-value signal is the stronger route diagnostic.

### Compute and deadline behaviour

- Same per-tick THINK budget and environment deadline were used for both
  Arena-N arms; cumulative THINK simulations differ (7,544 ACT; 9,560 PROBE)
  because the policies induce different readiness/episode trajectories.
- PROBE added 1,365,504 posterior-model draws. Six contexts are counted per
  model batch; fallback resamples are included. These are not interchangeable
  with rollout simulations.
- Allocator-call wall-clock: 2.416 s ACT vs 4.732 s PROBE (about 1.96×).
  Equal-total-compute superiority is not established.
- Eight-agent overload stress, one batch per tick for 40 ticks: every agent was
  served five times under equal urgency/deadline; cached fallbacks were
  preserved and PROBE was skipped for unserved agents. Allocator-only p95/p99
  are recorded in the raw result. Environment stepping and logging are excluded.
- `AgentRequest.service_age`, `ArenaN.last_served_tick`, and
  `AllocationResult.service_order` ensure age-based tie-breaking among agents
  with equal urgency/deadline, while preserving explicit priority ordering.

## Limitations and explicit deferrals

1. **No confirmatory test-seed result.** The master plan schedules global
   preregistration and seed freeze at P8 and full test experiments at P9. No
   frozen test seed has been read or used. No test seeds were accessed.
2. **No equal-total-compute result.** Posterior-model draws and rollout
   simulations are recorded separately, and wall-clock is secondary. No
   arbitrary conversion factor is imposed.
3. **No independent BAMCP review.** Exact T1 DP supplies an independent oracle
   for root action regret; it is not a second BAMCP implementation.
4. **No broad environment generalisation.** Arena-N is a synthetic finite-state
   abstraction. The shifting-policy H_eff calibration error is higher than
   the stationary cases.
5. **No T1 regret superiority.** Every tested PROBE sensitivity interval
   includes zero. Negative sample regret is not evidence of beating the
   Bayes-optimal expectation.
6. **Arena-N H_eff marginal diagnostic is mixed.** H_eff alone is negatively
   associated with route firing in the multi-episode extension, while the
   joint H_eff×EVPI-reduction signal is strongly positive.

## Artifacts and reproducibility

- Configuration: `configs/phase6/scientific_validation.yaml`
- Runner: `scripts/run_phase6_scientific_validation.py`
- Results: `results/phase6/P6_SCIENTIFIC_VALIDATION_RESULTS.json`
- Seed provenance: `results/phase6/P6_SCIENTIFIC_VALIDATION_SEED_MANIFEST.json`
- Report: `docs/phase6/P6_SCIENTIFIC_VALIDATION_REPORT.md`
- Earlier T1 report: `docs/phase6/P6_PROBE_DEVELOPMENT_REPORT.md`
- Integration/B8 sensitivity: `docs/phase6/P6_INTEGRATION_AND_B8_SENSITIVITY_REPORT.md`

The master plan remains byte-identical and authoritative. P7 has not started.
