# AETHER v6.69 — Continuation State

**Active line:** `current/v6.2`  
**Base:** complete v6.68 integrated workspace.

1. Read `CURRENT_STATUS_v6_69.md` and `docs/review/AETHER_v6_69_Isolated_Resources_and_BMPS_Tuning_Instrumentation.md`.
2. v6.69 adds a fresh-worker subprocess harness for direct-child peak RSS/CPU/wall time where POSIX `resource` is available. It is not container-wide accounting; detached descendants and GPU memory are not measured.
3. `measure_bmps_bo_tuning` counts objective vectors, development episodes, computation/STOP decisions and feature-MC variates. `measure_bmps_budget_protocol` separates training, shortlist validation and held-out test episode budgets.
4. BMPS instrumentation temporarily wraps module-global episode runner references under a process-local lock; do not use concurrently with other BMPS calls in threads in the same process.
5. GP/BO orchestration residual is reported as `tuning_seconds`; it is not a GP-only profiler. The 5,000 shortlist-episode source ambiguity remains unresolved.
6. Targeted tests: 43 passed. Full integrated suite NOT RUN / NOT VERIFIED.
7. No paper-scale BMPS, DQN 5M-step training, h=25 DP sweep, matched-resource benchmark, confirmatory seeds/runs, or gate promotion.
8. Next: add supported optional GPU sampler and broaden isolated-process adapter coverage; then synthetic cross-method parity tests. Do not launch confirmatory runs before applicable gate/review authorization.
