# AETHER v7.08 — Current Status

**Latest checkpoint:** v7.08 (4 December 2026)  
**Base checkpoint:** v7.05  
**Active branch:** `current/v6.2`

## Completed in v7.06–v7.08
- Added `isolated_family_runner_v706.py`, a spawn-based import-path worker that runs module-level comparator adapters without inheriting parent thread pools/CUDA contexts through `fork`.
- Added an explicit registry for bandit, VOC, BMPS, BAMCP, UCT, Exact DP and DQN adapters.
- Added one dispatch entry point, `run_isolated_family_adapter`.
- Direct-vs-spawn output and native-counter parity verified for bandit and Exact DP.
- Added spawn argument/target validation, timeout validation and execution-context provenance checks.
- Kept the legacy fork wrapper available for closure-based callers, clearly marked as legacy and potentially unsafe in multithreaded processes.

## Validation
- Combined selected suites: **87 passed** in 18.86 seconds.
- Spawn-specific family tests: 5 passed.
- Existing legacy fork wrapper tests emit 3 Python 3.13 multithreaded-process deprecation warnings.
- Python compilation: passed.
- AST: 181 Python files, 0 errors.
- JSON: 1,268 files, 0 errors.
- Full integrated suite: NOT RUN TO COMPLETION / NOT VERIFIED. The v7.05 full-suite timeout remains unresolved.

## Migration status
- Direct-vs-spawn parity verified: Bayesian bandit, Exact DP.
- Registered but not yet individually parity-verified: VOC, BMPS, BAMCP, UCT, DQN.
- DQN spawn serialization, CPU full lifecycle and GPU/CUDA semantics remain unverified.
- Registration is not evidence of completed family migration.

## Limitations
- Spawn requires picklable inputs; live model/agent objects may need explicit serialization specifications.
- Process-tree CPU/RSS/GPU remain sampled and can miss short-lived descendants.
- The legacy fork path remains POSIX-only and can warn/deadlock with active thread pools.
- No benchmark-scale, confirmatory or publication-confirmatory experiments; no tuning campaign; no gate promotion.

Gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

See `docs/review/AETHER_v7_06_v7_08_Spawn_Safe_Family_Isolation_Audit.md`.


Spawn startup/pickling failures now close both pipe endpoints and the sampler before propagating the error; targeted spawn/legacy-isolation regression after this hardening: 11 passed (three legacy-fork deprecation warnings).
