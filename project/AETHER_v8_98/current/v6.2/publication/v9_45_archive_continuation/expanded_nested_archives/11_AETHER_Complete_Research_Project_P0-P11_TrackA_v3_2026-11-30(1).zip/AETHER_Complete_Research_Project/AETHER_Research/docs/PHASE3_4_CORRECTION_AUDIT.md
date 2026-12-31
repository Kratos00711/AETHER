> **Historical status note (28 Nov 2026):** The P5-not-started statement below records the P3/P4 correction checkpoint before P5 implementation. It is superseded for current status by `docs/PROJECT_STATUS_AS_OF_2026-11-28.md` and `docs/PHASE0-5_SYNC_AUDIT.md`.

# P3/P4 correction audit — 28 November 2026

## Finding
The uploaded AETHER archive's local phase numbering did not match the
authoritative `source/TRIAGE_Master_Plan_v1.md`:
- Its local Phase 3 was a T1 multi-step fixed-continuation estimator study.
- Its local Phase 4 was statistical calibration of T1 forecasts and estimators.
- The master plan requires P3 = Arena-N and B0–B7, and P4 = THINK router.

## Correction
The previous T1 multi-step estimator and statistical-calibration work is
preserved as supporting validation. It is not relabelled as official P3/P4.
New official components are added under `src/triage/`:
- `envs/arena_n.py`
- `models/dirichlet_model.py`
- `planners/baselines.py`
- `planners/triage_policy.py`
- `experiments/run_phase3_arena_validation.py`
- `experiments/run_phase4_think_validation.py`

## Gate status
- P3 rules-level prediction relevance: passes for all 12 current policies at
  the initial state; broader trajectory/regime validation remains.
- P4 functional safety/unit tests: implemented and tested.
- P4 hard-budget/functional tests: pass. The paired development pilot does not
  establish a reward advantage over B5/B6; P4 uses substantially fewer
  simulations and appears to stop too early in some regimes. This is recorded
  as a negative/mixed result with a plausible, not yet causal, explanation.
- P5 is not started.

## Non-claims
This correction does not establish novelty, state of the art, generalisation
outside the implemented policy library, or empirical superiority. The
master plan remains authoritative for all subsequent work.
