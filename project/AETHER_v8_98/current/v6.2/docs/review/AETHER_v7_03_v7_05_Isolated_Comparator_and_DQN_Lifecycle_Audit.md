# AETHER v7.03–v7.05 — Isolated Comparator and DQN Lifecycle Audit

Date: 2026-12-04  
Base: v7.02  
Active branch: `current/v6.2`

## Scope and implementation

### v7.03 — whole-adapter isolation
Added `run_isolated_comparator(call, context, ...)` in `src/aether_v6/isolated_lifecycle_v700.py`. It executes a normal adapter callable in a fresh POSIX-fork worker. The callable must return `(output, ResourceRecord)`. The parent validates seed/test-manifest/world-manifest identity, preserves output and all native work/phase fields, and attaches outer wall time plus sampled process-tree CPU/RSS/GPU values and measurement-method provenance. Worker exceptions and timeout paths do not return a completed record.

This wrapper is a whole-adapter process boundary. It does **not** run each internal phase in its own process. Adapter-provided phase timings remain measured inside the child; outer wall includes fork startup and orchestration.

### v7.04 — DQN checkpoint I/O phases
`run_dqn_lifecycle_pipeline` accepts optional `checkpoint_load_path` and `checkpoint_save_path`. Restore is a `setup` phase; durable save is a `logging` phase. Training and held-out evaluation remain distinct, and the checkpoint I/O durations are not folded into either. Tests verify phase order and output artifact creation.

### v7.05 — regression and suite diagnosis
Added tests for output/native-count/phase preservation, worker exceptions and timeout failure. Existing comparator families were regression-tested in their direct adapters, but are not yet individually wired to the isolation wrapper.

## Comparator migration matrix

| Family | Direct common-pipeline adapter | Whole-adapter isolated wrapper | Family-specific isolated parity fixture |
|---|---:|---:|---:|
| Bayesian bandit | Yes | Not wired | No |
| Gaussian-tree VOC | Yes | Not wired | No |
| BMPS full protocol | Yes | Not wired | No |
| BAMCP Arena/Chain | Yes | Not wired | No |
| Generic finite-horizon UCT | Yes | Not wired | No |
| Exact DP | Yes | Not wired | No |
| DQN | Yes | Not wired | No (checkpoint phase test is direct) |

The generic wrapper has a synthetic direct-vs-isolated parity fixture. This is not evidence of all-family migration.

## Validation

- New isolated wrapper plus lifecycle tests: 6 passed.
- Advanced Exact-DP/DQN suite including DQN checkpoint I/O: 10 passed.
- Selected family/resource suites: 113 passed across bandit, VOC, search, BMPS, advanced baselines, isolated harness, resource sampling and pipeline assembly. These selected suites overlap with some other executions and are not a unique total.
- Full test collection: 533 tests.
- Four interleaved node-id partitions: partition 3 passed 133 tests in 10.08 seconds; partitions 1, 2 and 4 each hit 180-second command timeout. Full suite NOT VERIFIED.
- Fork generated Python 3.13's warning that forking a multithreaded process may deadlock. This is a real deployment qualification issue, especially with PyTorch/CUDA/thread pools.

## Limitations and interpretation

- POSIX `fork` only; no spawn/Windows implementation.
- Callable closure semantics rely on fork inheritance; not generally serializable or portable.
- Sampled CPU/RSS/GPU may miss short-lived descendants and are not kernel-exact high-water marks.
- Worker startup is included in outer wall; internal phase times remain adapter-local.
- No family-specific direct-vs-isolated parity established yet.
- No benchmark-scale or confirmatory experiment, no tuning campaign, and no gate promotion.

## Gate state

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

## Next work

Migrate one comparator family at a time with family-specific parity fixtures; prioritize spawn-safe command specifications, then DQN CPU lifecycle and separate CUDA safety assessment. Diagnose slow test modules individually rather than interpreting timed-out partitions as failures or passes.
