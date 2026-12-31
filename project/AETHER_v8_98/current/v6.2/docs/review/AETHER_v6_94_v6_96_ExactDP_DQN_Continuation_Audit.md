# AETHER v6.94–v6.96 — Exact-DP and DQN Continuation Audit

**Date:** 4 December 2026  
**Active branch:** `current/v6.2`  
**Base:** v6.93 full integrated workspace  
**Scope:** Exact-DP correctness and state-cap enforcement; DQN resumable training state; comparator counter semantics; focused adversarial regression.

## v6.94 — Exact-DP correctness and policy action

### Findings and changes

1. **State-cap enforcement defect repaired.** The prior `lru_cache.cache_info().currsize` check ran inside recursive calls before those calls had returned and entered the cache. Active recursion frames were therefore not included, and a nominal `max_states` could be exceeded. Replaced this with an explicit memo table plus an `in_progress` reservation set. A state is reserved before descending, so `len(cache) + len(in_progress)` cannot exceed the declared cap. Exceeding the cap raises `RuntimeError`; no approximate answer is returned.
2. **Independent exact-value oracle added.** Small instances are checked against a separate brute-force recursive implementation, not against the production memoization code.
3. **Root action exposed.** The solver now returns `optimal_action` (arm index or `None` for STOP), `action_label`, `stop_value`, and the best computation value when a computation is selected. STOP wins exact ties. This closes the prior interface gap where the function returned only a value and could not directly expose its recommended first metalevel action.
4. **Boolean validation hardened.** Boolean values are rejected in mixed numeric Beta-state vectors and for computation cost; NumPy coercion can no longer silently turn `True` into integer `1` before validation.

### Evidence

- Small finite-horizon exact-DP outputs match an independent recursive oracle within `1e-13` absolute tolerance.
- `max_states == observed_states` completes exactly; `max_states == observed_states - 1` fails closed.
- Root STOP/computation action behaviour is covered, including high-cost STOP and zero-cost computation examples.

## v6.95 — DQN resumable checkpoint

### Finding

The v6.93 checkpoint stored online/target network weights and a training-step count only. It omitted optimizer moments, replay-buffer contents/cursor, NumPy RNG state, loss history, completed-episode count, and the in-flight episode state. Such a checkpoint could not resume the same training trajectory.

### Changes

- Added checkpoint schema version 2 containing online and target weights, optimizer state, replay arrays and cursor, NumPy bit-generator state, training/gradient/episode counters, loss history, and current episode belief/budget/return/cost.
- Added strict `load_checkpoint` compatibility and shape/content validation for schema, algorithm, config, seed, replay, in-flight episode, counters and loss history.
- A mid-episode checkpoint cannot silently change computation cost on resume.
- Training return now reports `steps_executed` for the current call and `training_steps_total` separately. This makes repeated/chunked training calls auditable and avoids a pipeline adapter recording cumulative steps as if they were newly executed steps.
- The training episode state persists across calls instead of silently restarting at every `train()` invocation.

### Evidence

A 37-step uninterrupted CPU training run was compared with a 13-step run, checkpoint/restore, and 24-step continuation using the same configuration and seed. Online weights, target weights, replay contents/cursor, gradient-step count and completed-episode count matched exactly.

## v6.96 — Adversarial regression and integration check

- Added malformed checkpoint tests (configuration mismatch, replay shape mismatch, boolean counters), mid-episode cost mismatch, deterministic resume, exact-DP independent oracle, boolean input rejection, state-cap boundary and root-action tests.
- Re-ran the advanced baseline pipeline and relevant BMPS, Exact-DP, DQN, KG, comparator-pipeline, pipeline-assembly, baseline-instrumentation, resource-accounting and resource-sampling tests.

**Selected suite:** 164 passed, 1 existing sklearn Gaussian-process convergence warning.  
**Compileall:** passed for `src`, `tests`, `experiments`.  
**AST:** 176 Python files, 0 parse errors.  
**JSON:** 1,266 files, 0 parse errors.

## Remaining limitations / non-claims

- Full integrated test suite was not run to completion. The previously timed-out isolated resource-harness module remains NOT VERIFIED.
- Exact-DP horizon-25 feasibility is not established. The state cap is a fail-closed resource guard, not evidence of practical feasibility.
- DQN checkpoint schema v2 is an in-memory state dictionary. Atomic on-disk checkpoint writing, cross-device portability, CUDA RNG capture, and GPU bitwise-deterministic continuation are not established here. The exact continuation regression is CPU-only.
- DQN remains an explicit implementation variant, not verified author-code reproduction.
- Process-tree CPU/RSS, peak RSS, GPU memory, model setup and checkpoint serialization are not yet included in the comparator lifecycle measurement.
- No benchmark-scale, confirmatory, publication-confirmatory, or tuning runs were performed.

## Governance

All gates remain unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN. Historical P0–P11, Track A, and prior v6 evidence remain frozen/read-only.
