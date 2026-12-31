# AETHER — Research project for the TRIAGE framework

**Project identity:** AETHER  
**Research framework:** TRIAGE — Think, Probe, or Act

AETHER studies the decomposition of decision regret into compute-reducible and
information-reducible parts, then uses that decomposition to route decisions
and allocate shared compute across agents.

The authoritative research design remains
`source/TRIAGE_Master_Plan_v1.md`. The master plan defines the TRIAGE framework;
AETHER is the name of the overall research project and repository.

## Current implementation status

**Package version:** `aether-research` 1.8.0

- **P0:** setup, environment lock, novelty materials and integrity checks.
- **P1:** T1 repeated game and exact Bayes DP oracle.
- **P2:** posterior/EVPI and finite-computation estimator work.
- **P3:** Arena-N, contextual player policies, asynchronous readiness/deadline
  fallback, B0–B7 baselines, and broader state/trajectory oracle-relevance
  development diagnostics.
- **P4:** decomposition-aware THINK router with cost-penalised and
  budget-constrained modes, shared CRR semantics, and exact small-batch KG
  reference/validation.
- **P5:** shared-budget global heap allocator, four allocation baselines,
  dynamic P4 CRR refresh, exact per-epoch simulation budgets, sustained N sweep,
  paired statistical analysis, separate allocator-time comparison, and an
  optional exact-KG path for small batches.
- **P6:** T1 PROBE rule with importance reweighting and ESS fallback; B8 BAMCP-style baseline with rollout/root sensitivity controls; native Arena-N six-context/five-response PROBE rule; opt-in P5 THINK→PROBE→ACT allocation; per-policy held-out H_eff calibration; multi-episode Arena-N development evaluation; exact-DP B8 state-grid calibration; and overload/fair-service stress tests. The P6 master-plan development gate is met, with explicit limits on compute comparability, Arena-N H_eff marginal association, B8 external review, and confirmatory testing.
- **P7:** development shift-handling study with abrupt, single-context, gradual and scheduled shifts; no-forgetting and λ={0.90,0.97,0.99} sweep; row-wise categorical BOCPD; privileged oracle-known-shift reset diagnostic; recovery/censoring metrics; and an offline persistence-adjusted PROBE H_eff ablation. The P7 recovery-measurement gate is met on development seeds. BOCPD did not cross its alarm threshold in the tested regimes; no confirmatory claim is made.
- **P8:** preregistration supplement and exact E1–E7 seed registry; frozen code/config/runtime hashes; one-shot test-seed usage ledger; `prereg-freeze` Git tag required before any P9 run. The first candidate seed family was retired after dry-run exposure and replaced with a fresh untouched family.
- **P9:** all E1–E7 confirmatory experiments are complete and hash-bound in `results/phase9/P9_RUN_INDEX.json`. H1–H5 fail their registered primary gates. E3's original and amendment-1 seed families were retired without outputs; amendment 2 uses the historical P5 precision-qualified counts (30,30,117,40). E6 confirms a bounded forgetting benefit in the four synthetic shift regimes; BOCPD detects no shifts at its registered threshold.

The earlier T1 multi-step estimator validation and statistical calibration
study are retained as supporting validation. They are not relabelled as the
official Arena-N P3 or THINK-router P4 gates.

## Current cross-phase status

See `docs/PROJECT_STATUS_AS_OF_2026-11-29.md`, `docs/phase8/P8_FREEZE_REPORT.md`, `docs/phase9/P9_FINAL_EXECUTION_REPORT.md`, `docs/phase10/P10_CROSS_PHASE_ANALYSIS_REPORT.md`, and `docs/phase11/P11_RELATED_WORK_AND_NOVELTY_AUDIT.md` for the current P0–P11 evidence and publication boundary. The historical P0–P6 status snapshot remains at `docs/PROJECT_STATUS_AS_OF_2026-11-28.md`. The dated status snapshot in the master
plan is intentionally preserved unchanged.

Important: P4's reward-superiority gate is not passed. P5 development H3 was
only partially supported; the P9 confirmatory H3 gate fails. The original P5
relative precision target remains unmet at N=4 and N=16, although the approved
secondary absolute precision target passed on the historical P5 development
runs. P3's broader evidence is oracle-based and does not establish learned-model
generalisation. The P5 wall-clock study measures allocator-call time, not
end-to-end application latency. The P8 preregistration is frozen. P9 E1–E7 results and seed-use history are
complete. P10 cross-phase analysis is complete; P11 related-work and novelty
audit is preliminary and finds no defensible firstness claim. The project is
not yet ready for a full algorithmic research-paper submission; independent
expert review, external benchmark validation and venue/IP checks remain. See
`docs/DECISION_RECORD_2026-11-28.md` and `prereg/prereg_v1.md`.

## Setup

The preserved runtime target is CPython 3.13.5:

```bash
python -m venv .venv
. .venv/bin/activate  # Windows: .venv\\Scripts\\activate
python -m pip install -r requirements-py313.lock
python -m pip install --no-build-isolation --no-deps -e .
```

## Validation and reproduction commands

```bash
python -m pytest -q
python scripts/check_phase0.py
python scripts/check_runtime_lock.py
python -m compileall -q src scripts tests
python scripts/run_phase1_validation.py
python scripts/run_phase2_validation.py
python -m triage.experiments.run_phase3_arena_validation
python -m triage.experiments.run_phase3_broader_relevance
python -m triage.experiments.run_phase4_think_validation
python -m triage.experiments.run_phase4_development_investigation
python scripts/analyze_phase5_sustained.py
python scripts/analyze_phase5_precision.py
python scripts/verify_phase5_source_snapshot.py
python scripts/run_phase5_kg_sensitivity.py
python scripts/run_phase6_probe.py
python scripts/run_phase6_extended_development.py
python scripts/run_phase6_scientific_validation.py
python scripts/run_phase7_shift_validation.py
```

The original P6 T1 development evaluation is reproduced with `python scripts/run_phase6_probe.py`. The expanded 32-seed sensitivity is reproduced with `python scripts/run_phase6_extended_development.py`. The additional Arena-N multi-episode, H_eff calibration, B8 exact-DP state-grid, ESS fallback and deadline-fairness development study is reproduced with `python scripts/run_phase6_scientific_validation.py`. All use development seeds only; none accesses P8/P9 confirmatory test seeds.

The P5 release-reproduction command aggregates the checked-in immutable
`dev_chunks_final/` and `wallclock_chunks/` records. It regenerates the final
tables and reports without rerunning the experiments. The two
`run_phase5_*` modules are fresh experiment runners; running them directly
writes new development outputs and does not recreate the extended 117-seed
N=64 / 40-seed N=256 release sample. Do not use a fresh-run command as a
substitute for the release aggregation.


P3 writes its initial-state rules-level prediction-relevance report to
`results/phase3_arena/P3_ARENA_VALIDATION.json` and broader state/trajectory
development results to `results/phase3/P3_BROADER_RELEVANCE_RESULTS.json`.
P4 writes the historical pilot to
`results/phase4_think/P4_THINK_DEV_RESULTS.json` and the controlled CRR/KG/λ
investigation to `results/phase4/P4_DEVELOPMENT_INVESTIGATION.json`.
The checked-in P5 release study is aggregated to
`results/phase5/P5_ALLOCATOR_SUSTAINED_RESULTS.json` from immutable source
chunks in `results/phase5/dev_chunks_final/`; its seed/checksum manifest is
`results/phase5/P5_DEV_SEED_MANIFEST.json`. The separate equal-allocator-compute-
time result is `results/phase5/P5_EQUAL_WALLCLOCK_RESULTS.json`, with its own
seed manifest and immutable chunks. The original two-seed, three-tick
`P5_ALLOCATOR_DEV_RESULTS.json` is retained as a historical pilot and is
superseded by the revised dynamic-CRR controlled-budget experiment.

## Scientific limits

- Arena-N is a transparent finite-state abstraction, not a Unity simulation.
- B2 is an exact finite-horizon expectimax over the implemented ArenaState
  transition and contextual Dirichlet-count model; it is not a model of an
  arbitrary production game.
- P4's THINK index is a myopic Monte-Carlo knowledge-gradient/VOC heuristic,
  not an exact Bayes-optimal value of computation.
- P5's allocator consumes the P4 CRR-discounted KG index and refreshes the
  decomposition as per-agent rollout counts increase. Internal rollout samples
  update rollout estimates, not the real opponent posterior.
- The controlled-budget study uses 30, 30, 117, and 40 paired primary
  development seeds at N={4,16,64,256}, respectively, and 30 decision epochs
  per run; each method consumes the exact same total simulation budget per
  epoch. Secondary baselines use paired subsets at N=64.
- The separate wall-clock experiment equalises allocator-call compute time only;
  environment stepping and logging are excluded, and calls can overshoot the
  target because they are not interruptible.
- The original 10%-of-observed-effect precision target remains unmet at N=4
  and N=16. The separately approved absolute precision reanalysis is in
  `results/phase5/P5_PRECISION_REANALYSIS.md`; N=4 remains inconclusive.
- P3's broader prediction-relevance experiment is still an exact synthetic-
  policy oracle benchmark, not a learned-predictor generalisation test.
- P5's historical KG configuration uses 32 Monte-Carlo samples per batch; the
  exact calibration indicates material estimator noise at this setting. A
  small N=4 allocator pilot found exact enumeration much slower with no
  reliable regret difference. Historical results are not retroactively
  relabelled as exact-KG results; see the P5 KG sensitivity report.
- P4/P5 development-seed comparisons do not establish superiority on held-out
  test seeds. P5 equal-wall-clock results are a separate development comparison,
  not a substitute for the frozen confirmatory test-seed study.
- Passing tests establishes implementation consistency, not novelty or
  superiority over prior work.

The historical P0–P4 and P0–P5 audits are preserved at
`docs/PHASE0-4_SYNC_AUDIT.md` and `docs/PHASE0-5_SYNC_AUDIT.md`. The current
integration audit is `docs/PHASE0-6_SYNC_AUDIT.md`. The final P5 engineering/evidence audit is
`docs/phase5/PHASE5_FINAL_AUDIT.md`; the detailed per-N report is
`results/phase5/PHASE5_SUSTAINED_VALIDATION_REPORT.md`. See the P3, P4, P5 and P6
phase specifications, the decision record, and the new development reports
for implementation contracts and limitations. The P6 integration/B8 follow-up is
`docs/phase6/P6_INTEGRATION_AND_B8_SENSITIVITY_REPORT.md`. P7 methods, configurations, raw results and gate decision are in `docs/phase7/` and `results/phase7/`; the historical readiness handoff is retained for provenance.

## P6 PROBE implementation notes

- `src/triage/planners/probe.py` implements the T1 myopic probe rule using
  posterior likelihood reweighting, ESS diagnostics and conjugate resampling
  below M/4.
- `src/triage/planners/arena_probe.py` implements the corresponding rule on
  Arena-N's native six-context/five-response Dirichlet posterior. T1 posterior
  arrays are never coerced into Arena-N shape.
- `allocate_global(..., probe_enabled=True)` provides an opt-in P5
  THINK→PROBE→ACT path. It preserves the hard-deadline fallback and records
  posterior-model draws separately from the P5 simulation budget. These are
  different compute units; equal end-to-end compute has not yet been shown.
- `src/triage/planners/bamcp.py` exposes B8 rollout-policy and root-selection
  sensitivity controls. Its quality remains budget-sensitive and not yet
  validated against an independent BAMCP implementation.
- The original 64-seed development run is `P6_PROBE_DEVELOPMENT_RESULTS.json`.
  The expanded 32-seed sensitivity is `P6_EXTENDED_DEV_RESULTS.json`. Both
  are development-only; their paired regret intervals are wide and do not
  establish a PROBE improvement over exact T1 DP.
- The Arena-N/P5 path passes deterministic unit tests and a single-tick
  integration smoke test. The P6 multi-episode THINK→ACT vs THINK→PROBE→ACT
  Arena-N development evaluation is complete (see
  `docs/phase6/P6_SCIENTIFIC_VALIDATION_REPORT.md`); normalized reward
  superiority was not established. Combined simulation/posterior-sampling
  wall-clock accounting remains open.


## P8/P9 confirmatory protocol

- The frozen master plan remains byte-identical. The E1–E7 operational supplement is `prereg/prereg_v1.md`; exact seed derivations are in `prereg/seed_manifest_test.json`; their integrity binding is `prereg/freeze_integrity.json`.
- `docs/phase8/P8_FREEZE_PROTOCOL.md` describes the freeze procedure. `docs/phase9/P9_EXPERIMENT_MAP.md` maps each experiment to its runner and raw result.
- `scripts/run_phase9_all.py` is the original one-shot runner. Its first attempt completed E1/E2 and was interrupted during E3; the ledger preserves this and forbids replay of the original E3 streams.
- E3 amendment 1 was abandoned before output; its seed streams are retired. E3 amendment 2 is pre-registered in `prereg/amendment_E3_v2.json` and `docs/phase9/amendments/P9_E3_RUNTIME_AMENDMENT_2.md`, and restores the historical P5 precision-qualified counts (30,30,117,40). The final P9 run index records E1/E2, E3 amendment 2, and E4–E7.
- Do not run P9 from the post-results release branch; use the frozen tag in a fresh checkout for a separate reproduction. The checked-in P9 results and usage ledger are the authoritative run record.
- The IDS baseline is a one-step Dirichlet information-directed sampling comparator, not a multi-step optimal IDS solver. E1's EVPI reference is high-sample numerical, not analytic; the one-step fixed-continuation experiment does not close the full noisy multi-step split-sample question.


## P10/P11 analysis and publication boundary

The complete distribution contents and scientific status are recorded in `docs/RELEASE_MANIFEST_P0-P11.md`.

- P10 cross-phase report: `docs/phase10/P10_CROSS_PHASE_ANALYSIS_REPORT.md`; claim ledger and Pareto/shift/phase-diagram data are in `results/phase10/`.
- P11 related-work and novelty audit: `docs/phase11/P11_RELATED_WORK_AND_NOVELTY_AUDIT.md`; source search log is `results/phase11/P11_SEARCH_LOG.json`.
- The exact name TRIAGE is already used by a 2026 arXiv metacognitive resource-allocation framework. Keep it as a historical internal codename if needed, but use a descriptive paper title and explicitly cite that work.
- H1–H5 all fail their registered primary gates. Do not claim algorithmic superiority, firstness, state-of-the-art, or universal CRR predictive power. The positive shift-forgetting result is limited to the synthetic Arena-N regimes.
- P9 raw outputs are immutable. Any new algorithm, baseline, or threshold requires a new preregistration and disjoint seed family.
