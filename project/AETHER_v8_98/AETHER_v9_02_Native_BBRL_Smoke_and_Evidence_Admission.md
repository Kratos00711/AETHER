# AETHER v9.02 — Native BBRL Smoke and Evidence Admission

## Scope and classification

This version performs a single-condition native BBRL pipeline smoke using `RandomAgent` on the GC benchmark. Its only purpose is to validate executable invocation, offline agent serialization, decompression, experiment execution, result decompression, result parsing, and evidence admission. It is **not** a BEB/BFS3 comparison, a statistical evaluation, a 500-MDP protocol, or a paper-level reproduction.

The run was executed in `external_evidence/BBRL/native_pilot_v897/v902_native_smoke/`. The v8.95–v8.97 evidence and upstream BBRL source/binaries were not modified.

## Completed tasks (16)

1. Created a separate v9.02 native smoke directory with independent `bin`, `data`, and `logs` paths.
2. Copied the existing native `BBRL-DDS` executable into the isolated run directory.
3. Copied the existing native `BBRL-zlib` executable into the isolated run directory.
4. Copied the GC distribution input without changing the original evidence file.
5. Reused the existing v8.95 30-MDP safe experiment as an immutable smoke input.
6. Executed native offline-learning agent creation for `RandomAgent` with seed 902001.
7. Verified native agent output compression and decompressed the `.dat.zz` artifact.
8. Executed native `--run_experiment` with seed 902002 and one thread.
9. Verified native result compression and decompressed the result `.dat.zz` artifact.
10. Parsed the decompressed native result with the existing v8.94 result parser.
11. Confirmed 30 MDPs, 30 reward vectors, and 250 rewards in every vector.
12. Confirmed gamma 0.95, horizon 250, `safe_simulations=true`, and zero trailing bytes.
13. Recorded exact argument vectors, exit status, timeout status, stdout/stderr byte counts and hashes.
14. Recorded SHA-256 hashes and sizes for both binaries, inputs, outputs, and logs in an artifact manifest.
15. Added a fail-closed v9.02 admission module and 17 targeted tests covering metadata, malformed outputs, missing files, path traversal, and stage failures/timeouts.
16. Ran focused regression tests and compile checks; preserved all prior evidence and open limitations.

## Native execution results

| Stage | Result |
|---|---|
| Offline agent creation | Exit 0 |
| Agent decompression | Exit 0 |
| Experiment execution | Exit 0 |
| Result decompression | Exit 0 |
| Result parser | All required metadata checks passed |
| Evidence admission | PASS |

Native result SHA-256: `676a1c5a2463e5a28ab6e3d8f754f8ee4f4d3078c2cbcf4e8cb4bc1a11d8471b`

The complete machine-readable record and artifact manifest are in `external_evidence/BBRL/native_pilot_v897/v902_native_smoke/V9_02_NATIVE_SMOKE_REPORT.json`; a concise report is adjacent.

## Validation

- v9.02 targeted tests: **17 passed**.
- Focused BBRL/FDM/budgeted-subprocess regression: **399 passed, 910 deselected**.
- Python compile check: passed.
- Native command stages: 4/4 exit code 0; no timeout.

## Interpretation and limitations

The native plumbing is now exercised end-to-end for one RandomAgent condition. This does not demonstrate candidate-agent performance, establish fair compute budgets, resolve the BEB/BFS3 native-counter mismatch, or reproduce the paper's complete experimental protocol. The existing S3 notation ambiguity, incomplete F6, and historical GAP-06 safe-simulation discrepancy remain open. No historical protocol or result was silently rewritten.

## Next work

1. Extend native smoke to one low-parameter BFS3 condition in a new isolated directory.
2. Confirm that the v9.01 condition orchestrator can drive the native stages with exact hashes and admission checks.
3. Establish a defensible shared compute-budget metric before any BEB/BFS3 comparison.
4. Keep the full 500-MDP protocol gated until the unresolved protocol and accounting issues are closed.
