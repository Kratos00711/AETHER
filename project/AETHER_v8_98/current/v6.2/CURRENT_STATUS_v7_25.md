# AETHER v7.25 — Direct Pipeline Lifecycle and Preflight Checkpoint

**Date:** 4 December 2026  
**Active branch:** `current/v6.2`

## Completed
- Added `run_validated_direct_adapter` for opt-in lifecycle validation around direct (non-isolated) family adapter calls.
- The wrapper validates return shape, `ResourceRecord` integrity, and required phase fields before returning results.
- Extended `run_isolated_lifecycle` with the same development-only evaluation-contract preflight used by the isolated family dispatcher.
- Preflight occurs before output-directory creation or phase subprocess launch.
- Confirmatory stage is rejected; draft contracts remain development-only and do not allocate seeds or authorize experiments.

## Validation
- New direct lifecycle and lifecycle preflight tests: 5 passed.
- Combined focused regression group (runner, launcher inventory, direct lifecycle, lifecycle preflight, family preflight, lifecycle record, worker failure/pipe): 32 passed.
- `compileall` passed; AST parsed 173 Python files with zero errors.

## Limitations
- Direct lifecycle enforcement is opt-in: callers must use the wrapper. Existing external direct calls are not silently intercepted.
- No canonical confirmatory launcher was promoted from static inventory; further manual path tracing is required before any confirmatory run.
- Full integrated suite in one invocation remains unverified.
