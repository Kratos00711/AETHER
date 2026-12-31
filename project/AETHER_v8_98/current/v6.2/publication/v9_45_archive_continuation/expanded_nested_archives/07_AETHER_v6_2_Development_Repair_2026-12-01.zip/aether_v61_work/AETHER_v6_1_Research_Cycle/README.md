# AETHER v6 Research Cycle

This is a new, isolated development cycle. It does not overwrite or pool with AETHER P0–P11, Track A, or Track B v4/v5.

- `Master_Plan_v6.md` — current execution plan.
- `STATE.md` — resume state and gate status.
- `docs/Regret_Decomposition_v6.md` — sequential decomposition theorem and assumptions.
- `docs/G1_H4_Repair_Protocol.md` — repaired necessity and deadline gates.
- `docs/Baseline_Fidelity_Register.md` — canonical baseline scope/status.
- `docs/Algorithm_Implementation_Notes.md` — implementation equations and limitations.
- `prereg/prereg_v6_draft.md` — draft only; not frozen.
- `src/aether_v6/` — implementations.
- `tests/` — automated checks.
- `results/dev/` — development-only raw pilots and seed ledger.

**Important:** G1 has not passed, G4 is incomplete, G0 human review is outstanding, and no confirmatory seeds have been generated. Do not present development pilots as confirmatory evidence.


## Independent audit addendum

See `docs/Audit_Repair_Addendum_v6_2026-12-01.md` for the 1 December source audit, VOC prior/latent separation repair, Dynamic VOC vectorization, RNG stream separation, deadline-test correction, and current gate limitations. The current development test suite passes 53 tests when run from this directory with `PYTHONPATH=src`. This does not authorize confirmatory runs.


The v6.1 source audit also repaired BAMCP child-node registration (the earlier implementation did not build a persistent deeper UCT tree) and changed PROBE from a dominated one-observation action to a three-trial Beta-Binomial diagnostic batch. See `docs/BAMCP_Fidelity_Audit_v6_1.md`. G1 remains not passed; the corrected 32-root development pilot does not show BAMCP beating depth-2 expectimax.

Reproduction instructions are in `docs/REPRODUCE_v6_1.md`; run `./run_tests.sh` from the package root.

## v6.2 follow-on audit

See `docs/Audit_Repair_Addendum_v6_2_2026-12-01.md` and `CURRENT_STATUS_v6_2.md` for the multi-root VOC repair, estimator sample-independence contract, 56-test validation, and the exact-DP/BAMCP calibration diagnostic. The calibration identifies two persistent suboptimal root choices at 8,192 simulations; G1 remains blocked.
