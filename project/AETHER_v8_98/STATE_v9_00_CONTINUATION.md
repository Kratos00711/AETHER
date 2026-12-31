# AETHER Continuation State — v9.00

Continue from the v9.00 full workspace ZIP. Keep `current/v6.2` active; preserve frozen P0–P11 and Track A.

## Latest implementation
- `current/v6.2/src/aether_v6/bbrl_budget_pipeline_v900.py`
- `current/v6.2/tests/test_bbrl_budget_pipeline_v900.py`
- Uses `aether_v6.budgeted_subprocess_v899.run_whole_phase`.
- Sequential fail-fast pipeline; per-phase budgets; expected-output existence/size/SHA256; per-phase JSON logs; pipeline summary; analysis admission flag.
- Focused suite: `366 passed, 910 deselected`.

## Native preflight
- `BBRL-DDS --help`: successful, 0.00337 s.
- `BBRL-zlib --help`: timed out under a deliberately short 0.5 s cap; invalidated. Do not infer that `--help` is a supported zlib CLI or label this a functional test.
- Binary SHA-256 records in `external_evidence/BBRL/native_pilot_v897/v900_preflight/PIPELINE_SUMMARY.json`.

## Next phase priorities
1. Read native BBRL command semantics for each of the four actual pilot stages and create explicit argv builders.
2. Integrate those builders with the v9.00 pipeline without mutating upstream BBRL source or binaries.
3. Run one bounded, disposable end-to-end smoke condition with a known test experiment and isolated output paths.
4. Verify decompression output paths and parser admission after each phase.
5. Add run-order randomization and deterministic seed ledger.
6. Define a total-condition wall budget in addition to per-phase caps.
7. Establish isolated per-run cgroup accounting or retain sampled RSS only.
8. Freeze the confirmatory analysis plan before any test-set comparison.

## Preserved blockers
- S3 notation ambiguity unresolved; F6 generation incomplete; GAP-06 safe-simulations discrepancy unresolved.
- No 500-MDP full paper reproduction; no fair BEB-vs-BFS3 head-to-head.
- v8.96/v8.97 remain descriptive pilots only.
- No new uploads needed now: BBRL source, article, S1/S2/S3 integrated.
