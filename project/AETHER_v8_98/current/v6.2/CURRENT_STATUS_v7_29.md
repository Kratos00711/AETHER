# AETHER v7.29 — Engineering Hardening Checkpoint

**Date:** 4 December 2026  
**Active branch:** `current/v6.2/`  
**Parent:** v7.28

## Completed in this batch
- Replaced whole-adapter POSIX `fork` isolation with `spawn` plus bounded `cloudpickle` callable transport and the existing checksummed/size-limited result envelope.
- Added concurrent-safe pipe draining and unconditional child cleanup for timeout, failure, and interruption paths.
- Added source-structure regression coverage for contract propagation across bandit, VOC, BMPS, BAMCP, UCT, Exact-DP, and DQN direct family entrypoints.
- Reviewed all 15 RNG-bearing experiment scripts and recorded per-file SHA-256 hashes and source-based classifications.
- Added explicit, linked, exact-rational converted-work record support for heterogeneous native-unit panels under simulation/joint caps. Original native counters remain visible.

## Validation
- Spawn whole-adapter + converted-work + contract-propagation targeted suite: **22 passed** in 10.43 seconds at the last completed targeted run.
- Converted-work panel tests: **8 passed** in 0.07 seconds after introducing the explicit review record.
- Full integrated suite: **676 passed, 0 failed, 0 skipped**, 1 warning, 132.63 seconds; 105 test files.
- Warning: one existing scikit-learn Gaussian-process convergence warning. The previous 12 POSIX fork deprecation warnings no longer occur in this run.
- Canonical completion log/status: `diagnostics/integrated_suite_v729.log` and `diagnostics/integrated_suite_v729_status.json`.
- `python -m compileall -q src tests tools`: passed.
- AST validation: 217 Python files, 0 parse errors. JSON validation: 1,282 files, 0 parse errors.
- Launcher inventory refreshed: 109 Python files, 33 experiment scripts, 15 RNG-bearing scripts, 0 parse errors, 0 statically detected unguarded candidates.
- Historical preservation check against the v7.28 source archive: 2,018 non-active-branch files checked; 0 missing and 0 changed. Only the active `current/v6.2` branch and workspace README were updated.
- RNG source review: **15/15** inventoried files classified; runtime execution was not performed.

## Limitations
- `cloudpickle` serialization does not guarantee every captured native/CUDA/model object is portable; unsupported closures fail before launch.
- Spawn process startup contributes to end-to-end wall time.
- GPU/CUDA determinism remains unverified.
- Source audit is not runtime launcher discovery and does not establish seed preregistration.
- Converted-work structural validation cannot prove reviewer independence or calibration validity.
- Contract propagation tests establish code wiring, not canonical comparator fidelity or scientific acceptance.

## Scientific status
G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

No confirmatory seeds, experiments, tuning, gate promotions, or paper drafting. Track B v4 remains frozen; historical P0–P11 and Track A evidence remain preserved.
