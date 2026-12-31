# P7 readiness handoff after P6 scientific validation — P7 not started

**Prepared:** 28 November 2026  
**Project:** AETHER  
**Framework:** TRIAGE — Think, Probe, or Act  
**Scope:** Recommendations after the P6 integration follow-up; this document does not implement P7.

> Historical handoff: P7 was not started when this note was written. It is superseded by the completed development study and gate decision in `docs/phase7/`; it is retained unchanged in substance for provenance.

The frozen master plan defines **P7 as Shift handling** (forgetting sweep,
optional changepoint detection, and shift schedules), with recovery time as a
required measurement. P6's development-stage scientific gate is now met and the previously open
Arena-N, H_eff, compute-ledger and deadline-stress studies have been run. The
remaining external review and confirmatory freeze dependencies are explicitly
separated below; this document does not implement P7.

## A. P6 readiness items and disposition

### 1. Multi-episode Arena-N evaluation — COMPLETE (development-only)

Completed in run `AETHER-P6-SCI-DEV-2026-11-28-001`: 24 paired multi-agent
Arena-N episodes, four synthetic policy types, THINK→ACT control and
THINK→PROBE→ACT treatment. Results include cumulative reward, reward/event,
reward/served decision, deadline misses, policy breakdown and episode-cluster
intervals. The total-reward difference is positive, but normalized outcome
intervals include zero; no broad performance claim is made. The optional IDS baseline remains deferred because it is not part of the frozen P6 gate.

### 2. Compute accounting — RESOURCE LEDGER COMPLETE; equal-compute study OPEN

Added both complementary views:

- **Resource accounting:** simulations, posterior-model draws, fallback
  resamples, allocator calls, and measured wall-clock time as separate fields.
- **Timing comparison:** allocator-call wall-clock under the current pinned
  runtime, reported separately from environment stepping and logging. The new
  P6 study does not claim full application latency.

The report records THINK simulations, posterior-model draws (six contexts
per batch), ESS resamples, allocator calls and wall-clock. PROBE took about
1.96× allocator-call wall-clock in the current development run. No arbitrary
conversion is made between draws and rollouts; equal-total-compute performance
remains open and no equal-compute claim is permitted.

### 3. H_eff calibration — COMPLETE (development-only)

Implemented per-policy action/context frequencies from separate multi-agent
THINK→ACT pilot episodes and validated them on disjoint evaluation sessions.
Pilot-to-held-out total-variation distances: aggressive 0.041, defensive
0.090, reactive-counter 0.086, shifting 0.164. The shifting regime remains
least calibrated. Uniform frequencies remain a fallback baseline. No
evaluation episode was used to estimate its own H_eff frequencies.

### 4. B8 validation — EXACT-ORACLE CALIBRATION COMPLETE; EXTERNAL REVIEW DEFERRED

Expanded beyond the one-step sanity check: B8 was evaluated against exact
T1 DP root action values over 25 reachable belief states, three replicates per
state, and 256/512/2,048 simulations. At 2,048 simulations, mean exact action
regret is 0.0131 (state-cluster 95% CI [0.0027, 0.0279]); agreement is 0.852
when the exact action gap exceeds 0.05. This is oracle calibration, not proof
of independent BAMCP equivalence. Before B8 becomes a decisive comparator:

- obtain an independent researcher/code review of posterior sampling per
  trajectory, belief-state updates, tree keys, root selection and backups;
- or implement a separately structured reference BAMCP and compare seeded tiny
  cases. Until then, B8 is a bounded baseline, not a decisive comparator.

### 5. Confirmatory protocol — DEFERRED TO P8/P9 BY MASTER-PLAN SEQUENCE

No test seeds have been touched. The master plan places the full preregistration
and seed freeze at P8, followed by test experiments at P9. The P6 development
configuration, estimator settings, H_eff pilot method, B8 grid, bootstrap
method and development seed manifests are now recorded. The P6 confirmatory
supplement must be incorporated into the global P8 freeze; it is not silently
labelled as preregistered here.

### 6. Deadline and fairness stress — COMPLETE (bounded overload test)

Completed an eight-agent, one-batch-per-tick overload over 40 ticks. Each
agent was served five times under equal urgency/deadline with service-age
tie-breaking; unserved agents retained cached fallback, PROBE was skipped, and
misses were logged. Allocator-only p95/p99 are recorded. Full environment plus
logging latency and arbitrary urgency/deadline starvation are still outside
this bounded stress test.

## B. P7 design recommendations once the P6 gates are satisfied

### 7. Separate shift types

Define at least abrupt shifts, gradual drifts, and scheduled strategy changes.
Specify whether a shift affects one context row or the full response model.
Keep the environment and policy schedule fixed across methods within each
paired scenario.

### 8. Compare forgetting and changepoint methods fairly

Include no forgetting, a predeclared fixed-forgetting sweep, a changepoint
method, and an oracle-known-shift reference. Tune forgetting/changepoint
thresholds only on development seeds. Keep the oracle reference clearly
labelled as a privileged-information reference, not a theoretical performance bound or executable competitor.

### 9. Measure recovery, not just average reward

Predefine shift detection delay, post-shift cumulative regret, recovery time
to a stated performance band, false-alarm rate, and adaptation cost. Report
both per-shift and aggregate results with paired uncertainty intervals.

### 10. Revisit PROBE after a shift without changing its definition silently

A stationary H_eff estimate can overvalue or undervalue information reuse
around a regime change. In P7, evaluate whether the context-reuse estimate
should be conditioned on the current regime or expected regime persistence.
Keep the P6 baseline unchanged and treat any new shift-aware probe rule as an
explicit ablation, with a separate configuration and result ID.

## C. P7 entry gate

P6 development-stage requirements 1, 3 and 6 are complete; item 2 has a
transparent resource ledger but no equal-compute comparison; item 4 has exact-DP
state-grid validation but awaits independent external review; item 5 is
sequenced to P8/P9. These dispositions and their expected impact are explicit.

**Historical disposition at preparation (28 November 2026):** P7 had not started at that time; the decision then was “P7 has not started.” This handoff is superseded by the P7 development report and gate decision; it does not change the authoritative master plan, authorize test-seed use, or assert confirmatory P6 superiority.
