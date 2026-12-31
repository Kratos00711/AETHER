# AETHER v7.21 Change Log

**Date:** 4 December 2026  
**Active branch:** `current/v6.2`

## v7.21 — Spawn transport, direct preflight, and runtime lifecycle enforcement

### 1. Spawn result-pipe deadlock correction
- `run_spawn_isolated_adapter()` now polls and drains the worker result pipe while the child is still alive.
- This avoids a classic pipe-capacity deadlock where a worker blocks in `Connection.send()` on a large valid result while the parent waits for process exit before calling `recv()`.
- Timeout behavior remains bounded; timed-out workers are terminated, joined, and killed if necessary.
- Added an 8 MiB spawn-worker result regression test, above ordinary OS pipe capacities.
- This addresses one concrete transport deadlock mechanism. It does not establish that every previous mixed-suite timeout had the same cause.

### 2. Direct experiment-entrypoint preflight
- Added `evaluation_entrypoint_guard_v721.py`.
- Optional draft-contract preflight is now available directly at the bandit, VOC, BMPS, BAMCP, UCT, exact-DP, and DQN lifecycle entrypoints.
- The check runs before algorithm validation/computation in each entrypoint when a contract is supplied.
- A draft contract rejects `execution_stage="confirmatory"`; it cannot allocate seeds or authorize confirmatory execution.
- Legacy calls omitting the contract retain existing behavior. This is an explicit guardrail, not a global mandatory preregistration system.

### 3. Runtime lifecycle enforcement
- `run_isolated_family_adapter()` now validates the completed `ResourceRecord` against the family lifecycle declaration before returning it.
- This applies to every completed call through the integrated isolated-family dispatcher, not only test fixtures.
- It checks populated finite nonnegative required phase fields. It does not certify semantic phase boundaries or algorithmic correctness.

### 4. Tests
- Added `tests/test_spawn_result_pipe_v721.py`.
- Added `tests/test_entrypoint_preflight_v721.py`.
- Focused guard/review/lifecycle/envelope/repeatability group: **39 passed**.
- Pipeline integration group (advanced baseline, bandit, BMPS, search, VOC, new entrypoint and large-payload tests): **50 passed**.
- Complete test collection: **608 tests collected**.
- Full-suite run was attempted but timed out after 600 seconds at approximately 53% progress. A verbose run also timed out at 180 seconds around 48%. The full integrated suite is **NOT VERIFIED** as one clean run.
- A separate isolated run of `tests/test_ids_high_precision_v611.py` passed **8 tests**; its slowest case took 15.49 seconds.
- No test failures were observed in the completed portions or targeted groups. Timeout is not counted as a pass.

### 5. Scientific boundary
- No confirmatory seeds, benchmark-scale experiments, tuning campaigns, or independent replications were run.
- No G0–G6 gate status changed.
- Historical P0–P11, Track A, Track B v1–v4, and frozen Track B v4 confirmatory evidence remain unchanged.
- No manuscript or paper-writing work was performed.
