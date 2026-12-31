# AETHER v6.96 — Current Status

**Latest checkpoint:** v6.96 (4 December 2026), based on v6.93.  
**Active branch:** `current/v6.2`.

Completed as one connected v6.94–v6.96 batch:
- Replaced the Exact-DP recursive cache-size guard with reservation-aware state-cap enforcement. Active recursive states count against the cap; cap overflow fails closed.
- Added independent small-instance exact-DP recursive-oracle tests.
- Exposed the root optimal metalevel action (compute arm index or STOP), with STOP preferred on exact ties.
- Rejected boolean Beta-state entries and boolean computation cost.
- Replaced weights-only DQN checkpoints with schema-v2 resumable state containing optimizer, replay, RNG, counters, loss history and in-flight episode state.
- Added strict checkpoint compatibility/content validation and mid-episode cost consistency.
- Made DQN `steps_executed` per-call, with `training_steps_total` separate, so repeated calls do not inflate pipeline phase counts.
- Added adversarial regressions for exact-DP cap boundaries, root action, checkpoint corruption and deterministic CPU resume.

Validation:
- Selected regression suite: **164 passed**, 1 existing sklearn Gaussian-process convergence warning.
- Compileall: passed for `src`, `tests`, `experiments`.
- AST: 176 Python files, 0 errors.
- JSON: 1,266 files, 0 errors.

Not completed / not verified:
- Full integrated suite NOT RUN / NOT VERIFIED.
- Prior isolated resource-harness timeout remains NOT VERIFIED.
- Exact-DP horizon-25 feasibility remains unmeasured; the cap is a safety guard, not a performance result.
- DQN CPU continuation matched exactly for the tested split-run, but atomic on-disk checkpoints, CUDA RNG capture, cross-device portability and GPU bitwise determinism are not established.
- DQN remains an explicit implementation variant, not verified author-code reproduction.
- Process-tree CPU/RSS, peak RSS/GPU memory, model setup and checkpoint serialization remain outside comparator lifecycle measurement.
- No benchmark-scale, confirmatory, publication-confirmatory or tuning campaign was run.

Gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

See `docs/review/AETHER_v6_94_v6_96_ExactDP_DQN_Continuation_Audit.md` and `STATE_v6_96_CONTINUATION.md`.
