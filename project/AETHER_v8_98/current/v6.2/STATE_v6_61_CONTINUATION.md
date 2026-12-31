# AETHER v6.61 — Continuation State

**Date:** 2026-12-03  
**Active increment:** VOC rollout likelihood and adaptive-sequence audit  
**Base:** Complete v6.60 integrated workspace.

## Resume sequence
1. Read this file, `CURRENT_STATUS_v6_61.md`, and `docs/review/AETHER_v6_61_VOC_Rollout_Calibration_Audit.md`.
2. Preserve historical P0–P11, Track A, Track B and all earlier v6 evidence unchanged except explicitly recorded append-only governance updates.
3. Treat the v6.26 eight-seed calibration JSON as summary-only evidence. Do not fabricate ordered rollout sequences or compute autocorrelation/HAC/batch-means from the summaries.
4. `mean(rollout returns) - Q*` is deviation from optimal Q*, confounding finite UCT continuation-policy gap and sampling error; do not call it pure Monte Carlo bias.
5. Use `rollout_sequence_diagnostics_v661.py` only when actual ordered raw sequences are available. Its HAC/batch-means outputs are sensitivity diagnostics, not calibrated inference.
6. Keep G0 OPEN, G1 NOT PASSED, G2/G3/G5 OPEN, G4 OPEN / NOT PASSED, G6 NOT FROZEN.
7. Do not generate environments, worlds, UCT searches, evaluation episodes, tune policies, generate seeds, or run confirmatory experiments until relevant approvals/gates permit it.

## Next dependency
Before new VOC calibration data collection, preregister a fixed-continuation-policy arm to isolate sampling variability from persistent-UCT policy adaptation, preserve every ordered return and resource counter, and include the target depth/branching regime. No exploration coefficient is selected by this increment.
