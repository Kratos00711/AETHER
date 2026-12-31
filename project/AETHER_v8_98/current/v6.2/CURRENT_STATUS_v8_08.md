# AETHER current status — v8.08

Active branch: `current/v6.2`. Latest integrated batch: v8.05–v8.08.

## Delivered
- **v8.05:** common executable adapter for the independent tabular BEB-KN, SBOSS and BFS3/FSSS Python references; validates request identity and envelope digests; records selected action, planner diagnostics, wall/CPU time and posterior fingerprint; reports one-step posterior-mean reward regret only.
- **v8.06:** explicit per-decision wall/CPU budget accounting. Budget overruns are post-hoc classifications, not hard interruption. Method-specific counters are not treated as comparable across algorithms.
- **v8.07:** multi-metric paired analysis aligned by case/seed/budget, deterministic paired bootstrap, exact sign tests and Holm family-wise adjustment. Development analysis only.
- **v8.08:** hash-pinned configuration/case/seed/artifact reproduction manifest, artifact-root and symlink containment checks, environment/package provenance, and validated manifest identity comparison. Output equivalence still requires comparing result artifacts separately.

## Validation
- New-batch tests: 44 passed.
- Complete focused Bayesian-RL selection (`tests/test_bayes_rl*.py`): 204 passed in 5.95s.
- Full repository suite: attempted; timed out at approximately 62% progress. It is **not** counted as passed.
- Four CLI help checks passed. End-to-end CLI workflow passed: v8.01 request creation → v8.05 Python-reference execution → v8.06 resource assessment → v8.07 paired panel → v8.08 artifact manifest verification. The smoke uses a tiny synthetic fixture and is not a benchmark result.
- New Python files passed AST parsing; new JSON files parsed successfully.

## Preservation
- Parent v8.04 archive entries checked: 4229.
- Parent files missing: 0. Parent files modified: 0.
- New workspace files: 20.
- Historical P0–P11, Track A, frozen Track B evidence and earlier checkpoints preserved byte-for-byte.

## Source and scientific limits
The public upstream repository metadata was inspected. It identifies the C++ BBRL repository, its `src/` and CMake layout, GPL-2.0 license, and changelog entries for BFS3/SBOSS/BEB plus a historical SBOSS `--delta`/`--C` parser bug. However, source acquisition failed: repository tree retrieval was unavailable and local `git ls-remote` failed before an HTTP response because DNS resolution failed. No immutable source commit or archive digest was obtained.

The new execution path runs independent Python references, not upstream C++. One-step reward regret is not policy regret. Resource overrun status is post-hoc. The paired panel is not confirmatory. Manifest identity is not output equivalence. No native execution, algorithm parity, confirmatory experiment, gate promotion or paper claim is established.

## Research gates — unchanged
- G0: OPEN
- G1: NOT PASSED
- G2: OPEN / INCOMPLETE
- G3: OPEN / NOT DEMONSTRATED
- G4: OPEN / NOT PASSED
- G5: OPEN / INCOMPLETE
- G6: NOT FROZEN
