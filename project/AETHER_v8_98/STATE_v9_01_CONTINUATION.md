# AETHER Continuation State — v9.01

Continue from this complete v9.01 workspace. Keep `current/v6.2` active and preserve frozen P0–P11 and Track A.

## v9.01 implementation
- `current/v6.2/src/aether_v6/bbrl_protocol_v901.py`
- `current/v6.2/tests/test_bbrl_protocol_v901.py`
- CLI builders follow the BBRL-DDS and BBRL-zlib manuals.
- Deterministic randomized condition order and deterministic separate offline/run seed streams.
- Total wall deadline is recalculated before each phase; v9.00 watchdog applies the remaining cap to each subprocess.
- Condition summaries persist in `CONDITION_PLAN_SUMMARY.json`.

## Validation
- 16 new tests passed.
- Focused selection `pytest -q tests -k 'bbrl or fdm or budgeted_subprocess'`: 382 passed, 910 deselected.

## Next work (v9.02, target >=12 tasks)
1. Inspect experiment/agent/result files for one selected existing test pair and hash them.
2. Run only a disposable native one-condition pipeline, first RandomAgent as a plumbing check, then one candidate method only if all stages pass.
3. Verify decompressor's actual output naming behavior and enforce path existence.
4. Verify parser admission after result decompression.
5. Confirm command argv against manuals and existing v8.95-v8.97 logs.
6. Ensure every stage uses isolated run-specific paths.
7. Capture stdout/stderr hashes and exact argv.
8. Capture binary and input hashes.
9. Verify output parse metadata (MDP count, reward vector count/length, gamma, horizon, trailing bytes).
10. Add timeout cleanup test with descendant process.
11. Add end-to-end native smoke regression where environment supports it.
12. Revisit safe-simulation discrepancy without rewriting historical experiment evidence.

## Open blockers
- S3 notation ambiguity unresolved; F6 generation incomplete; GAP-06 remains open.
- v8.96/v8.97 pilot settings are unmatched; do not claim fair comparison.
- No full 500-MDP paper reproduction.
- No new uploads needed now; original BBRL source, paper, and S1/S2/S3 are integrated.
