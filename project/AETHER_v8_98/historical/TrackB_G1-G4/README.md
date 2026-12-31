# AETHER Track B

Track B is a separately controlled follow-on study. Resume from `STATE.md`, especially its latest **Resume update** section.

## Current scientific status
- Stage 0: setup and AI-only adversarial review complete; independent human review remains outstanding.
- Stage 1: Stateful Arena-Deep v2 implemented. The corrected development G1 v3 evaluation failed against tuned expectimax. A predeclared v4 development redesign is currently running; no G1 pass is claimed.
- Stateful testbed includes probe cost/observation, persistent investment state, and state-dependent delayed harvest reward.
- G2–G6 are not complete. No confirmatory seed manifest or confirmatory results exist.

## Integrity
- P0–P11 and Track A v3 are retained under `reference/` and are read-only.
- No P9 seeds or raw results were rerun or modified.
- Track B development roots are in `configs/trackB/development_seed_roots.json`; these roots are not confirmatory and must never be relabeled as such.
- Do not describe any gate as passed unless its saved gate report and analysis outputs exist.

## Main entry points
- `STATE.md`: canonical resume state.
- `gate_spec.md`: versioned gate definitions and amendments.
- `docs/decision_log.md`: default decisions and rationale.
- `docs/definitions_v2.md`: working estimands and notation.
- `docs/G0_AI_review.md`: AI-only adversarial review.
- `docs/testbed_spec.md`: testbed specification.
- `src/triage_b/arena_deep_stateful.py`: stateful Arena-Deep v2 and exact DP.
- `src/triage_b/posterior_sampling_stateful.py`: posterior-sampled full-trajectory planner.
- `tests/`: Track B-local correctness and integrity tests.
