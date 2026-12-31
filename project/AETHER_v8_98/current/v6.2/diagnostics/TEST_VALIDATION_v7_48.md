# AETHER v7.48 Test and Static Validation Record

**Date:** 2026-12-05  
**Environment:** Linux x86_64, Python 3.13.5, CPU-only.

## Test coverage

- Pytest collection: **766 tests**.
- Focused tests directly covering the new toy references, property grid, calibration artifact/loader, comparator review, budget integration, and existing v7.42 budget contract: **28 passed, 0 failed, 0 skipped**.
- A broad ordinary-suite attempt was run with the known process/spawn-sensitive modules excluded. It again timed out at approximately 56% progress. This is not a pass, and the full 766-test partitioned rerun is incomplete.
- The v7.43 parent had 742/742 partitioned test coverage; that parent result is not being substituted for a v7.48 full-suite result.

## Static validation

- `python -m compileall -q src tests tools`: passed.
- AST parse: 252 Python files, zero syntax errors.
- JSON parse: 1,302 JSON files, zero parse errors.
- Local calibration artifact digest verified by loader tests.
- Comparator adversarial review source hashes verified by tests.

## Local timing calibration

The v7.46 calibration used one warm-up, 11 timed replicates, and five calls per replicate for each fixed microbenchmark. The recorded hardware and workload fingerprints are embedded in `diagnostics/LOCAL_NATIVE_WORK_CALIBRATION_v746.json`. These measurements are local diagnostic evidence only.

## Boundaries

No confirmatory experiment, confirmatory seed, tuning campaign, gate promotion, or external independent review occurred. No Windows/macOS, alternate Python, GPU, or remote CI validation was performed. Software validation is not evidence of scientific superiority or broad comparator fidelity.
