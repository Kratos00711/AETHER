# AETHER v6.69 — Current Status

**Increment:** isolated subprocess resource measurement and BMPS tuning instrumentation.  
**Date:** 3 December 2026.  
**Base:** complete v6.68 integrated workspace.

## Deliverables
- `src/aether_v6/isolated_resource_harness_v669.py`
- `src/aether_v6/bmps_tuning_instrumentation_v669.py`
- `tests/test_isolated_resource_harness_v669.py`
- `tests/test_bmps_tuning_instrumentation_v669.py`
- `docs/review/AETHER_v6_69_Isolated_Resources_and_BMPS_Tuning_Instrumentation.md`
- `docs/review/AETHER_v6_69_Instrumentation_Contract.json`
- `STATE_v6_69_CONTINUATION.md`

## Validation
- Targeted tests: **43 passed** across v6.69 isolated-resource/BMPS tuning tests and v6.64/v6.66/v6.67/v6.68 regression groups.
- Full integrated suite: **NOT RUN / NOT VERIFIED**.
- Python AST compilation and package JSON validation: passed.

## Resource measurement semantics
- Fresh Python worker runs one direct child command with `shell=False`.
- POSIX child `RUSAGE_CHILDREN` provides direct-child peak RSS and user+system CPU; wall time is measured by the parent and includes worker startup.
- stdout/stderr retained; timeout status explicit.
- GPU memory remains missing; detached descendants are not guaranteed to be included; this is not container-wide accounting.
- BMPS BO counts objective weight vectors, development episodes, decisions and scalar Beta feature variates.
- Budget protocol separately records training, shortlist validation and held-out test episodes. `tuning_seconds` is a residual after measured episode-evaluation time, not a GP-only profile.
- BMPS temporary module-global wrappers are not safe to use concurrently with other BMPS calls in threads in the same process.

## Not performed
No paper-scale BMPS, DQN 5,000,000-step training, h=25 DP sweep, matched-resource benchmark, confirmatory seed generation or confirmatory run. No gate promotion.

## Gate state — unchanged
G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.
