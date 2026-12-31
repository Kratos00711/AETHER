# AETHER Track B — Execution Snapshot

Updated: 30 November 2026

## User authorization
The user authorized the full Track B v2 workflow, including proceeding through confirmatory execution after the freeze, without requiring a literal confirmation phrase. This does not waive the preregistration, gate, seed integrity, or one-shot requirements.

## Current status
| Stage | Status |
|---|---|
| 0 Setup and G0-AI | Complete as AI-only review |
| 1 Arena-Deep and G1 | Prototype in progress; G1 not run |
| 2 Estimators/calibration | Partial prototype calibration only; G2 not run |
| 3 Methods/baselines | Not complete |
| 4 Power/runtime/external benchmark | Not complete |
| 5 Preregistration/freeze | Not complete |
| 6 Confirmatory run | Not run |
| 7 Analysis/manuscript | Not complete |
| 8 Reviewer package/archive | Not complete |

## New work in this checkpoint
- Full-Scope Master Prompt v2 adopted as controlling plan.
- Root `gate_spec.md`, `docs/decision_log.md`, `docs/environment.md`, and `docs/testbed_spec.md` created.
- G1 margin `delta_nec=0.02` and G3 margin `delta_head=0.01` predeclared before any gate run.
- 64 fresh-entropy development-only roots created.
- Exact depth-d expectimax with exact B1 continuation terminal evaluator implemented and tested.
- Focused suite: 14 passed.

## Integrity
No confirmatory seeds were generated or consumed. No G1–G6 gate is claimed passed. Original P0–P11 and Track A v3 archives remain read-only. The old P9 seed ledger and raw results were not replayed.
