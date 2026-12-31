# AETHER v7.21 — Engineering Checkpoint

**Date:** 4 December 2026  
**Active branch:** `current/v6.2`  
**Previous checkpoint:** v7.20  
**Current checkpoint:** v7.21

## Completed

1. Fixed a concrete spawn result-pipe deadlock risk by draining results concurrently with child execution. Added an 8 MiB payload regression test.
2. Added optional draft-contract preflight to all seven direct comparator-family entrypoints: bandit, VOC, BMPS, BAMCP, UCT, exact-DP, and DQN lifecycle.
3. Integrated recorded-lifecycle phase validation into the isolated-family dispatcher so completed family records are checked before they are returned.

## Validation

- Focused v7.21/v7.20/v7.19 guard, review, lifecycle, envelope and repeatability tests: **39 passed**.
- Pipeline integration group plus new spawn and entrypoint tests: **50 passed**.
- Full test collection: **608 tests collected**.
- Full suite attempted with a 600-second limit; timed out around 53%. A verbose attempt timed out at 180 seconds around 48%. Therefore full suite remains **NOT VERIFIED** as one clean run.
- `tests/test_ids_high_precision_v611.py`: **8 passed** in isolated execution.
- The large-payload spawn regression passed; the old suite-wide timeout is not conclusively attributed to this pipe deadlock.

## Scientific status — unchanged

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

No confirmatory seeds or experiments, benchmark-scale runs, tuning, independent reproduction, or gate promotions were performed. Frozen Track B v4 evidence and historical materials remain unchanged. No paper-writing work was performed.

## Next development sequence

1. Use a bounded per-file/per-partition runner to identify which remaining test groups dominate the suite-wide runtime; record timeouts as timeouts, never as passes.
2. Add failure-injection tests for spawn worker crash, malformed envelope, timeout termination, and parent interruption.
3. Add lifecycle-record validation for all direct pipeline return paths, or clearly constrain the enforceable boundary to the isolated dispatcher.
4. Verify that every confirmatory launcher/seed allocator is separated from draft-only preflight; do not create confirmatory seeds.
5. Reassess G0–G6 only against registered scientific evidence requirements.

Do not start manuscript writing. Keep `current/v6.2` active and preserve all historical/frozen evidence.
