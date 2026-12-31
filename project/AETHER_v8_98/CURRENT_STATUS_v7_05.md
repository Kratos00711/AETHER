# AETHER v7.05 — Current Status

**Latest checkpoint:** v7.05 (4 December 2026)  
**Base checkpoint:** v7.02  
**Active branch:** `current/v6.2`

## Completed in v7.03–v7.05
- Added `run_isolated_comparator`, a POSIX-fork whole-adapter wrapper for existing callable comparator adapters.
- Preserves adapter output, native work unit/count, and component phase timings/counters.
- Adds outer process wall time and sampled process-tree CPU/RSS/GPU measurement provenance.
- Validates returned resource-record seed/world provenance against the supplied `ExecutionContext`.
- Worker exception and timeout paths fail closed without returning a completed record.
- DQN lifecycle optionally accounts checkpoint restore under `setup` and checkpoint save under `logging`.
- Added regression coverage for direct-vs-isolated output/counter parity, failure, timeout and DQN checkpoint I/O phase accounting.

## Validation
- Targeted selected suites: **113 passed** (bandit, VOC, search, BMPS, Exact-DP/DQN, lifecycle, isolated harness and resource/pipeline contracts; suites overlap in contents).
- A disjoint full-suite partition: **133 passed**.
- Full collection: **533 tests collected**.
- Four-way full-suite partition attempts: partitions 1, 2 and 4 timed out at 180 seconds; partition 3 passed 133. Full suite **NOT VERIFIED**.
- New isolated wrapper suite plus lifecycle suite: 6 passed. DQN advanced-baseline suite including checkpoint I/O: 10 passed.
- Fork emitted Python's multithreaded-process deprecation warning.

## Not completed / not verified
- Comparator families have not yet been individually wired to `run_isolated_comparator`; per-family direct-vs-isolated parity fixtures remain outstanding.
- Wrapper isolates a whole adapter call, not each internal phase as a separate worker.
- POSIX `fork` only; spawn/Windows support is not implemented. Fork safety with active thread pools, CUDA contexts and production GPU workloads is not established.
- Process-tree CPU/RSS/GPU remain sampled; very short-lived descendants may be missed.
- Checkpoint load/save are phase-accounted in the DQN adapter, but a full isolated DQN GPU lifecycle is not verified.

No benchmark-scale, confirmatory or publication-confirmatory runs; no tuning campaign; no gate promotion.

Gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
