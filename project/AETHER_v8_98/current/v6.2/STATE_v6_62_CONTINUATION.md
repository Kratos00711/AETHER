# AETHER v6.62 — Continuation State

**Date:** 2026-12-03  
**Active increment:** BMPS paper-grid, exact-reference and protocol audit  
**Base:** Complete v6.61 integrated workspace.

## Resume sequence
1. Read this file, `CURRENT_STATUS_v6_62.md`, `docs/review/AETHER_v6_62_BMPS_Paper_Grid_and_Exact_Reference_Audit.md`, and `docs/review/AETHER_v6_62_BMPS_Grid_Preflight.json`.
2. Preserve historical P0–P11, Track A, Track B and all earlier v6 evidence unchanged except explicitly recorded append-only governance updates.
3. Treat the Callaway et al. BMPS cost values as a source-reported range `[1e-4, 1e-1]`; do not present the seven-point geometric candidate grid as the authors' exact discrete grid.
4. The active BMPS package lacks the paper's DQN comparator. Current GP/EI BO settings and 3,000 feature-MC draws/call are not source-code-verified paper settings.
5. Exact-DP state-vector upper bounds at k=2..5 and 24 computations are 20,475; 593,775; 10,518,300; and 131,128,140. Do not claim full-grid DP feasibility without measured memory/runtime validation.
6. BMPS v6.62 tests validate input contracts and protocol preflight only; they do not establish policy performance or paper replication.
7. Keep G0 OPEN, G1 NOT PASSED, G2/G3/G5 OPEN, G4 OPEN / NOT PASSED, G6 NOT FROZEN.
8. Do not run paper-scale BMPS tuning/evaluation, DQN training, large DP sweeps, generate confirmatory seeds, or execute confirmatory experiments until the relevant reviewer and gate approvals are recorded.

## Recommended next dependency
Resolve exact BMPS cost values and optimizer settings from supplementary/source material or qualified reviewer approval; decide how to handle DQN; and perform a resource-only exact-DP feasibility assessment on explicitly authorized development resources. Only then propose a locked, role-appropriate baseline protocol with matched computation and end-to-end wall-clock accounting.
