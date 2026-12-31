# AETHER v7.22 — Continuation State

Active branch: `current/v6.2`  
Latest checkpoint: v7.22  
Previous checkpoint: v7.21

## v7.22 implementation
- Isolated worker runner now always terminates and reaps a live worker on exceptional exits, including parent interruption.
- EOF from a crashed worker is surfaced as an explicit missing-result RuntimeError.
- Added failure injection for worker crash, timeout, malformed/checksum-invalid envelope and parent interruption.
- Added `tools/run_tests_bounded_v722.py`, a per-file diagnostic runner with a hard deadline and process-group cleanup.

## Validation boundary
- Focused tests: 31 passed.
- Bounded runner smoke test: one file / 15 tests passed.
- Broad 99-file sweep stalled within the outer execution window after the first ten files. Do not report all-file success.
- Full integrated suite remains NOT VERIFIED.
- Direct pipeline lifecycle validation is not universally integrated; enforcement currently applies to isolated-family dispatch.
- No canonical confirmatory launcher/seed allocator was established by the code inventory; do not infer that all execution paths are covered.
- No confirmatory seeds, experiments or gate promotions.

## Next steps
1. Diagnose the all-files bounded-runner stall and test side effects.
2. Profile slow test files individually, particularly BMPS/DQN/VOC/BAMCP.
3. Add direct-pipeline lifecycle checks where family return contracts support them.
4. Audit concrete confirmatory launchers and seed sources before any confirmatory execution.
5. Reassess G0–G6 only against registered scientific evidence requirements.

Do not write the paper. Preserve P0–P11, Track A, Track B v1–v4 and frozen v4 confirmatory evidence. Keep `current/v6.2` active.
