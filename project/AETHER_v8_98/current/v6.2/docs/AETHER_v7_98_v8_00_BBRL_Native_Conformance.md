# AETHER v7.98–v8.00: BBRL native conformance infrastructure

## v7.98 — digest-pinned native execution adapter

Added an opt-in JSON-stdin/JSON-stdout subprocess adapter. It is plan-only by default and requires both `execute=True` and `allow_native_execution=True`. It checks executable permissions and an exact lowercase SHA-256 digest, uses argv execution with `shell=False`, bounds runtime and output, and rejects malformed output. The adapter does not build upstream source and does not establish parity.

## v7.99 — semantic record contract

Added method-specific required metrics and validation for record identity, counts, finite metrics, posterior normalization (SBOSS), and nonnegative regret. This is schema-level validation only; it does not prove that an implementation computes the intended algorithm.

## v8.00 — reproducibility manifests

Added canonical case-set sorting and hashing, duplicate identity rejection, and a run manifest that records reference/native digests and environment/toolchain metadata. Native execution remains `not_run` unless a later separately authorized run records it. A native digest means only that a digest was supplied, not that it was verified by this module.

## Validation and evidence limits

Focused BBRL suite: 86 tests passed. Python AST validation passed for all eight new Python files; the new diagnostic JSON parses successfully. The new tests use controlled local fixtures only. No upstream BBRL source snapshot, native BBRL binary, native/reference differential run, algorithm parity result, or research-gate promotion is claimed. G0 remains OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
