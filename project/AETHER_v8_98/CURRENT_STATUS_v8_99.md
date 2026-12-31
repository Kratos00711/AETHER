# AETHER Current Status — v8.99

- Active branch: `current/v6.2`.
- Latest checkpoint: v8.99, parent v8.98.
- Added fail-closed whole-phase subprocess budget runner with POSIX process-group termination and invalidation of timed-out/partial results.
- Added cgroup-v2 `memory.peak` reader; current runtime counter is shared and not attributable to an individual run, so no per-method OS high-water figure is claimed.
- Focused regression: 354 passed, 910 deselected.
- Runner is not yet integrated into native BBRL phase orchestration; real-command cap smoke test remains a gate.
- No BEB-vs-BFS3 comparison or 500-MDP reproduction was run.
- S3 notation, F6 generation, GAP-06 safe-sim discrepancy remain open.
- No new uploads needed: BBRL source, main article, and S1/S2/S3 are integrated.
