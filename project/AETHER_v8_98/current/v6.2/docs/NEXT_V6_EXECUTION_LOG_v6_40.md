# AETHER v6 execution log — v6.40

## 2026-12-02 — v6.40 per-state UCT visitation instrumentation

- Added exact visited state keys and per-state node visit counts to UCT policy extraction diagnostics.
- Added v6.40 replay experiment, preserving v6.37 deterministic world/search seed functions and frozen exploration grid.
- Replayed 48 worlds × 8 search replicates × 4 candidate leaves × 3 coefficients × 2 depths × 2 reward models: 18,432 candidate records and policy maps.
- Added decomposition of common-visited disagreement, full-map disagreement, one-sided visitation, and jointly unvisited fallback states.
- Added tests for exact mask/count consistency, deterministic masks, and distinction between fallback and visited states.
- Targeted tests: 10 passed. Python compilation passed.
- Full integrated suite remains NOT VERIFIED. No confirmatory seeds or tuning changes.
- Research gates remain open/not passed as recorded in CURRENT_STATUS_v6_40.md.
- Next: v6.41 within-world replicate-level regret/disagreement analysis; no causal claims.
