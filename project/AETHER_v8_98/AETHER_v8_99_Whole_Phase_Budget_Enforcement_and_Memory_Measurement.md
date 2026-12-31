# AETHER v8.99 — Whole-Phase Budget Enforcement and Memory Measurement

**Date:** 2026-12-05  
**Parent:** v8.98  
**Active line:** `current/v6.2`  
**Scope:** introduce a reusable fail-closed whole-subprocess-phase wall-clock cap; test timeout behavior, process-group cleanup, partial-output rejection, and cgroup-v2 memory-peak reader. No BEB/BFS3 benchmark comparison was run.

## 1. Implementation

Added `src/aether_v6/budgeted_subprocess_v899.py` and tests in `tests/test_budgeted_subprocess_v899.py`.

`run_whole_phase`:
- accepts an argv vector (never a shell command string);
- validates budget and polling-related configuration;
- starts a new POSIX session/process group;
- enforces a timeout on the complete subprocess phase;
- sends SIGTERM to the process group on timeout, then SIGKILL if required;
- records elapsed wall time, return code, timeout state, captured output, and cleanup policy;
- marks output valid only when the process completed normally with exit code zero;
- explicitly labels the cap as `whole_subprocess_phase` and warns that it is not a per-decision cap.

A cgroup-v2 reader was added for `memory.peak`. Missing, unreadable, or malformed values return `None`, not zero. This is only a reader: it does not isolate a subprocess in its own cgroup or reset a shared cgroup high-water counter.

## 2. Validation

Focused command:

```bash
python -m pytest -q tests -k 'bbrl or fdm or budgeted_subprocess_v899'
```

Result: **354 passed, 910 deselected in 10.53s**.

The five new tests cover:
1. normal successful phase is marked valid;
2. timeout is marked invalid and partial output is rejected as a result;
3. POSIX descendant process group is terminated on timeout;
4. invalid budget is refused;
5. cgroup-v2 `memory.peak` parsing and unavailable/malformed behavior.

## 3. Measurement boundary and caveats

- The cap applies to one complete subprocess phase only. It does not enforce a per-decision compute budget and must not be described as such.
- A timed-out phase can retain stdout/stderr for diagnosis, but its result is invalid and must not enter performance analysis.
- The cgroup-v2 `memory.peak` file visible in this runtime is shared by the enclosing environment. Its current value is not attributable to an individual BEB/BFS3 run and is therefore not reported as a method measurement.
- A future scaled experiment should place each method/phase in a dedicated cgroup (or another isolated OS accounting boundary) before treating `memory.peak` as per-run high-water memory.
- The runner has not yet been wired into the native BBRL four-stage pilot pipeline. Integration and real-command smoke validation remain required before benchmark execution.

## 4. Decision

The enforcement primitive and failure semantics are unit-tested. This advances the comparison readiness gate, but does **not** authorize a confirmatory head-to-head yet. Next: integrate this runner with the existing BBRL phase orchestration, test real native commands under deliberately short caps, and validate isolated memory accounting. Keep BEB beta=1.0 and BFS3 K=1,C=2,D=15 as pilot anchors only; define the confirmatory grid separately.

## 5. Preserved blockers

- S3 paired sampled Z-test notation ambiguity remains unresolved.
- F6 formula generation remains incomplete.
- GAP-06 safe-simulations protocol discrepancy remains open.
- No 500-MDP full reproduction has been performed.
- No fair BEB-vs-BFS3 head-to-head has been run.
- v8.96/v8.97 pilot values remain descriptive diagnostics only.
- Frozen P0–P11 and Track A evidence remains unchanged; `current/v6.2` remains active.

**Evidence upload reminder:** no new source uploads are needed at this checkpoint; the BBRL source, main article, and official S1–S3 supplements remain integrated.
