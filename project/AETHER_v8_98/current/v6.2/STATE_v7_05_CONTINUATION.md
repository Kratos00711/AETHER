# AETHER v7.05 — Continuation State

Active branch: `current/v6.2`  
Latest checkpoint: v7.05  
Base checkpoint: v7.02

## Completed
- POSIX-fork whole-adapter isolation wrapper preserving output/native counts/phase fields.
- Outer wall and sampled process-tree CPU/RSS/GPU measurement provenance.
- DQN checkpoint load/save included in setup/logging phase accounting.
- Direct-vs-isolated wrapper parity, failure and timeout tests.
- Targeted selected suites: 113 passed; one disjoint suite partition: 133 passed.

## Open limitations
- Full suite collected 533 tests; partitions 1, 2 and 4 timed out at 180 seconds, partition 3 passed 133. Full suite NOT VERIFIED.
- Comparator-specific migration and direct-vs-isolated parity fixtures remain to be implemented for bandit, VOC, BMPS, BAMCP/UCT, Exact DP and DQN.
- Wrapper is whole-adapter isolation, not per-phase worker isolation.
- Fork emitted multithreaded-process warning; spawn/Windows and GPU/threadpool safety unverified.
- CPU/RSS/GPU process-tree values are sampled and may miss short-lived descendants.

## Next connected batch
1. Migrate individual comparator family entry points and create direct-vs-isolated parity fixtures.
2. Replace fork dependency with spawn-safe serializable worker specifications where feasible; keep nonserializable adapters explicitly ineligible.
3. Run DQN checkpoint load/train/evaluate/save under isolated CPU process and separately assess CUDA safety.
4. Diagnose slow test partitions with per-module duration profiling and rerun long modules independently.
5. Require resource-method parity in comparator eligibility.

No confirmatory seeds, tuning or gate promotion authorized.

G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.
