# AETHER P0–P7 synchronization and evidence audit

**Date:** 29 November 2026  
**Release:** 1.7.1  
**Master plan:** `source/TRIAGE_Master_Plan_v1.md`

## 1. Integrity boundary

The master plan remains byte-identical to the approved frozen copy:

`c87ccd47477780c52edd32743353b5bfef6605b5ff6a04ac49ef70dbf0a3e9e6`

P0–P6 source, configs, historical raw results, reports and decision records are
retained. P7 is additive. No P8/P9 confirmatory test seeds were accessed.

## 2. P7 implementation

- `src/triage/models/changepoint.py`: row-wise categorical BOCPD with
  independent context run-length posteriors, Dirichlet-multinomial predictive
  probabilities, context reset, and normalized posterior checks.
- `scripts/run_phase7_shift_validation.py`: paired seed-controlled development
  experiment, summary bootstrap, recovery/censoring analysis, and offline
  PROBE-persistence ablation.
- `configs/phase7/shift_validation.yaml`: experiment design and seed role.
- `results/phase7/P7_SHIFT_VALIDATION_RESULTS.json`: full per-seed/per-method
  traces and aggregate statistics.
- `results/phase7/P7_SHIFT_VALIDATION_SEED_MANIFEST.json`: development seed
  provenance; test-seed access explicitly false.
- `docs/phase7/P7_SHIFT_VALIDATION_REPORT.md` and
  `docs/phase7/P7_GATE_DECISION.md`: scientific report and gate disposition.

## 3. P7 evidence audit

The run has 40 paired seeds per regime, four regimes, six methods and 150
steps per run (960 runs total). It uses 5,000 paired seed-bootstrap replicates.
The methods are no forgetting, λ=0.90/0.97/0.99, row-wise BOCPD and an
oracle-known-shift reset diagnostic. Regimes are abrupt full-model, abrupt
single-context-row, gradual full-model, and scheduled full-model changes.

λ=0.90 has lower mean cumulative normalized regret than no forgetting in all
four development regimes, with paired 95% intervals below zero. This is not a
universal forgetting-factor claim. The oracle method is given the shift
schedule and is a privileged-information reference, not a theoretical performance bound.

BOCPD's predeclared 0.25 alarm threshold is not crossed in any of the 200
shift events. Maximum post-shift probabilities are low (about 0.09–0.11), and
pre-first-shift false-alarm rate is zero. The result is explicitly negative for
changepoint detection. The PROBE persistence adjustment changes no route in
20 matched snapshots; it is an offline H_eff sensitivity check only.

Recovery uses a 0.05 normalized-regret band, 10-decision rolling windows and
10 consecutive windows. The analysis distinguishes recovery, no degradation,
and failure to recover within the finite horizon. Detection delay, false
alarms, post-shift cumulative regret, prequential NLL, and raw time series are
retained.
Recovery medians are conditional on recovered events and recovery-status
fractions are descriptive point estimates; bootstrap intervals are not reported
for those secondary recovery summaries. Paired 95% intervals are reported for
cumulative normalized regret. P8 must freeze an inferential procedure if
recovery is promoted to a confirmatory endpoint.

## 4. Protocol boundaries

- No master-plan hypothesis, metric, margin, or phase order was changed.
- P6 PROBE definition and historical P0–P6 results remain unchanged.
- All P7 seeds are development-only and separate from P8/P9 confirmatory runs.
- The P7 study is synthetic Arena-N evidence; it does not establish external
  game generalization, novelty, or superiority over prior work.
- P8 must freeze the code, grids, margin and test seeds before P9 E1–E7.

## 5. Validation

Final release checks are recorded in `TEST_RESULTS.txt`. SHA-256 manifests
cover the released project files. The final ZIP is tested after clean
extraction, not only in the working directory.

## 6. Final release validation

- `python -m pytest -q`: 186 passed.
- `scripts/check_phase0.py`: PASS.
- `scripts/check_runtime_lock.py`: PASS (28 exact-pinned distributions).
- `python -m compileall -q src scripts tests`: PASS.
- Package install/import version: 1.7.1.
- Clean-extraction ZIP validation is performed for the release artifact.
