# AETHER v6.99 — Current Status

**Latest checkpoint:** v6.99 (4 December 2026), based on v6.96.  
**Active branch:** `current/v6.2`.

Completed as one connected v6.97–v6.99 batch:
- Added atomic DQN checkpoint persistence with same-directory temporary file, file fsync, atomic replace, cleanup on failure and best-effort POSIX directory fsync.
- Added trusted-file disk restore with explicit map_location and strict in-memory checkpoint validation.
- Verified CPU disk round-trip and continuation against the uninterrupted training route on a deterministic fixture.
- Verified simulated write failure preserves an existing checkpoint and removes temporary artifacts.
- Hardened isolated-harness timeout/sample-interval validation against NaN and infinity.
- Re-ran isolated timeout/descendant cleanup tests; targeted harness module passes.
- Added CPU/RSS/GPU measurement-method provenance to ResourceRecord and isolated measurement adapter.
- Matched-comparison preflight now rejects missing or mismatched measurement provenance for requested CPU/RSS/GPU comparisons.
- Added adversarial regression tests for corrupt/missing checkpoints, atomic-write failure, nonfinite harness controls and resource-scope mismatch.

Validation:
- Broad selected regression suite: **138 passed** (overlapping focused batch: 110 passed; do not sum these as unique tests).
- Isolated resource-harness module: 8 passed.
- Python compileall: passed for `src`, `tests`, `experiments`.
- Python AST: 176 Python files, 0 errors.
- JSON: 1,266 files, 0 errors.
- Workspace/package manifests and ZIP integrity: see checkpoint manifest.

Not completed / not verified:
- Full integrated suite NOT RUN / NOT VERIFIED.
- The historical long combined isolated-resource-harness timeout is not proven resolved; the targeted module passed in 12.04 seconds.
- DQN checkpoint files use pickle-based PyTorch serialization: load only trusted files.
- CPU disk continuation is tested; cross-device/GPU bitwise continuation and GPU RNG reproducibility are not established.
- Checkpoint I/O remains outside the DQN comparator lifecycle timing.
- Process-tree CPU aggregation and OS-exact RSS/GPU high-water measurement remain unavailable; method provenance now prevents mixing scopes in matched comparisons.
- Exact-DP horizon-25 feasibility remains unmeasured; DQN remains an explicit variant, not author-code reproduction.
- No benchmark-scale, confirmatory, publication-confirmatory or tuning campaign was run.

Gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

See `docs/review/AETHER_v6_97_v6_99_DQN_Persistence_and_Resource_Fairness.md` and `STATE_v6_99_CONTINUATION.md`.
