# AETHER v7.21 — Continuation State

Active branch: `current/v6.2`  
Latest checkpoint: v7.21  
Previous checkpoint: v7.20

## v7.21 implementation
- Spawn worker parent now drains the one-shot result pipe while the child remains alive, preventing send/recv pipe-capacity deadlock for large results.
- Added 8 MiB spawn payload regression test.
- Added direct optional development preflight to bandit, VOC, BMPS, BAMCP, UCT, exact-DP, and DQN lifecycle entrypoints.
- Isolated-family dispatcher validates required lifecycle phase fields on each completed record.

## Validation boundary
- Focused guard/review/lifecycle/envelope/repeatability tests: 39 passed.
- Pipeline integration + new preflight/spawn tests: 50 passed.
- 608 tests collected.
- Full-suite attempt timed out after 600 seconds at approximately 53%; verbose attempt timed out at 180 seconds around 48%. Full suite remains NOT VERIFIED.
- The concrete pipe deadlock risk is fixed and regression-tested, but the entire prior mixed-suite timeout is not proven to have had that root cause.
- No confirmatory seeds/experiments or gate promotions.

## Next steps
1. Bounded per-file/per-partition runner to localize remaining suite runtime bottlenecks.
2. Spawn failure-injection tests: crash, malformed result, timeout kill/reap, parent interruption.
3. Extend lifecycle validation or explicitly constrain its scope to the isolated dispatcher.
4. Audit confirmatory launchers and seed allocation paths for hard separation from draft contracts.
5. Reassess G0–G6 only when registered scientific evidence requirements are met.

Do not write the paper. Preserve P0–P11, Track A, Track B v1–v4 and frozen v4 confirmatory evidence. Keep `current/v6.2` active.
