# P7 gate decision — Shift handling

**Decision date:** 29 November 2026  
**Run:** `AETHER-P7-SHIFT-DEV-2026-11-29-001`  
**Release:** `aether-research` 1.7.1  
**Evidence class:** development-only

## Gate

The authoritative master plan's P7 gate is **“Recovery time measured.”**

**MET — development measurement gate**

Recovery-to-band is measured for each method and each shift event. The report
separates (i) recovery after observed degradation, (ii) no measurable
post-onset degradation, and (iii) failure to regain the band within the finite
horizon. The experiment includes the forgetting sweep, optional changepoint
ablation, and abrupt, gradual, single-context, and scheduled shift schedules.

## Experiment

- 40 paired development seeds per regime; 960 method × seed × regime runs.
- 150 decisions per run; 15% shared exploration schedule and common outcome
  random numbers across methods.
- Methods: no forgetting, exponential forgetting λ ∈ {0.90, 0.97, 0.99},
  row-wise categorical BOCPD (hazard 1/40), and oracle-known-shift reset.
- Four regimes: abrupt full-model, abrupt single-context row, gradual full-model
  drift, and two scheduled full-model changes.
- Primary outcome: cumulative normalized decision regret (payoff range 7).
- Recovery band: normalized rolling regret ≤0.05, using 10-decision windows
  and 10 consecutive windows after an observed degradation.
- 5,000 paired seed-bootstrap replicates for 95% confidence intervals.

## Main development findings

Paired cumulative-regret difference is method minus no forgetting:

| Regime | No forgetting mean | λ=0.90 mean | Paired difference (95% CI) |
|---|---:|---:|---:|
| Abrupt full model | 32.926 | 18.487 | -14.440 [-16.608, -12.313] |
| Abrupt single context | 21.787 | 17.482 | -4.305 [-6.378, -2.451] |
| Gradual full model | 31.133 | 17.097 | -14.036 [-15.867, -12.209] |
| Scheduled full model | 31.840 | 20.355 | -11.485 [-13.077, -9.993] |

The λ=0.90 sweep member has lower development regret than no forgetting in
all four tested regimes. This is evidence for these synthetic schedules only;
λ=0.90 is not selected as a universal optimum and must be retuned only on
permitted development data before any future freeze.

Recovery-delay medians are conditional on events classified as recovered;
recovery-status fractions and medians are descriptive point estimates without
bootstrap confidence intervals. Paired 95% intervals are reported for the
primary cumulative-regret outcome. If recovery is promoted to a confirmatory
endpoint, P8 must freeze its inferential procedure before test-seed access.

The oracle-known-shift reset is a schedule-oracle reference with privileged
knowledge of shift timing. It is not an executable competitor or a formal
regret bound.

## Negative and limiting findings

1. **BOCPD detection:** the detector did not cross the predeclared 0.25 alarm
   threshold in any regime. Detection success was 0/40 abrupt-full, 0/40
   abrupt-single-context, 0/40 gradual, and 0/80 scheduled shift events. Mean
   maximum post-shift changepoint probabilities were approximately 0.094,
   0.111, 0.109, and 0.097. The pre-first-shift false-alarm rate was zero.
   BOCPD's lower regret than no forgetting in this run must not be described as
   successful changepoint detection.
2. **PROBE persistence:** the separate P7 persistence-adjusted H_eff ablation
   changed the P6 route in 0 of 20 matched snapshots. It provides no evidence
   of routing benefit. The P6 PROBE definition and historical results remain
   unchanged.
3. **Synthetic scope:** Arena-N is a transparent finite-state abstraction;
   no external-game generalization is established.
4. **Development only:** the seeds are not confirmatory. No P8/P9 test seeds
   were accessed.

## Reproducibility and artifacts

- Config: `configs/phase7/shift_validation.yaml`
- Runner: `scripts/run_phase7_shift_validation.py`
- BOCPD implementation: `src/triage/models/changepoint.py`
- Raw data: `results/phase7/P7_SHIFT_VALIDATION_RESULTS.json`
- Seed provenance: `results/phase7/P7_SHIFT_VALIDATION_SEED_MANIFEST.json`
- Full report: `docs/phase7/P7_SHIFT_VALIDATION_REPORT.md`

The master plan is preserved byte-for-byte (SHA-256
`c87ccd47477780c52edd32743353b5bfef6605b5ff6a04ac49ef70dbf0a3e9e6`).

## What remains

P7's development measurement gate is met. P8 is still required to freeze the
code, grids, margin, seed lists and preregistration; P9 must then run E1–E7 on
untouched test seeds. P7 does not authorize using confirmatory seeds early,
retroactively selecting a final forgetting factor, or making superiority,
novelty, or generalization claims.
