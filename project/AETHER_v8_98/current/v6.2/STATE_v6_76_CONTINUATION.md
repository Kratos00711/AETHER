# AETHER v6.76 — Continuation State

**Active branch:** `current/v6.2`  
**Latest batch:** v6.75 audit + v6.76 implementation  
**Date:** 3 December 2026

## Completed
- v6.75 identified seven end-to-end resource-contract issues, including phase mislabelling, merged BMPS validation/test timing, descendant cleanup, measurement provenance, missing phase aggregation, and an incomplete heterogeneous-native-unit counter-cap guard.
- v6.76 requires explicit phase labels for isolated commands; adds validation/test timing fields; makes POSIX command timeout cleanup process-group-aware; records CPU/RSS/GPU measurement provenance; adds strict phase-record aggregation; and completes native-counter cap guarding.
- BMPS protocol records now preserve training, validation, test, and residual tuning/orchestration durations separately.

## Validation
- 53 focused tests passed across six resource/instrumentation modules.
- Python compileall passed for `src`, `tests`, and `experiments`.
- AST parse: 161 Python files passed.
- JSON parse: 1,257 package JSON files passed.
- Full integrated suite NOT RUN / NOT VERIFIED.

## Measurement caveats
- CPU seconds from `RUSAGE_CHILDREN` are direct-child CPU, not process-tree CPU.
- RSS prefers sampled process-tree sum; fallback `ru_maxrss` is direct-child high-water RSS.
- GPU memory is optional, selected-device NVML process allocation sampling; not requested/unavailable remains distinct from a measured zero.
- POSIX timeout cleanup kills ordinary descendants in the command process group; deliberately detached/new-session descendants may escape. Non-POSIX cleanup is direct-child only.
- Aggregated `end_to_end_wall_seconds` must be measured around the whole pipeline independently; it is never inferred from summed subprocess durations.
- Native work units remain method-specific and must not be scalarized across families.

## Gate state — unchanged
G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.

## Restrictions
No benchmark-scale runs, DQN 5M-step training, h=25 exact-DP sweep, new seeds, confirmatory runs, or gate promotions. No changes to historical P0–P11, Track A, Track B frozen evidence, or prior v6 development results.

## Recommended next batch
- **v6.77 audit:** verify that every comparator's actual orchestration wrapper includes setup, training, tuning, validation, test, scoring, logging, and process-level overhead in one measured pipeline record; inspect phase omissions and concurrency assumptions.
- **v6.78 implementation:** add a fail-closed per-method pipeline assembly layer and tests that reject missing phases, overlapping phase accounting, incomplete measurement provenance, and incomplete evaluation coverage.
- Continue protocol/design work only; obtain qualified independent human review before any confirmatory seed/run authorization.
