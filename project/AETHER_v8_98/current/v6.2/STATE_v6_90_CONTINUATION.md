# AETHER v6.90 Continuation State

- Active branch: `current/v6.2`.
- Base checkpoint: v6.89.
- Current checkpoint: v6.90.
- BMPS protocol seed is now required to equal `ExecutionContext.algorithm_seed`.
- BMPS instrumentation independently reconstructs and checks the held-out test seed manifest against `ExecutionContext.test_seed_manifest_sha256`.
- Protocol integer parameters and seeds reject booleans; instrumentation no longer casts caller budgets before validation.
- Episode computation counter output must be a non-boolean integer.
- `tuning_seconds` is residual orchestration, not a pure GP timer.
- Focused BMPS suite: 54 passed; broader selected integration suite: 81 passed, 1 sklearn GP convergence warning. Compileall passed; AST 171 and JSON 1,263 parsed without errors.
- BMPS common v6.80 pipeline integration remains pending; existing wrapper still uses temporary module-global patching with a serial-use limitation.
- Full integrated suite NOT RUN / NOT VERIFIED; isolated resource harness remains NOT VERIFIED after prior timeout.
- No new benchmark/confirmatory runs, tuning campaign, or gate promotions.
- Preserve all historical/frozen evidence and prior branches.
- Gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
- Next: refactor BMPS protocol into authentic phase boundaries, integrate through v6.80 common pipeline, then add adversarial/resource-accounting regression coverage. Exact DP and DQN remain after BMPS.
