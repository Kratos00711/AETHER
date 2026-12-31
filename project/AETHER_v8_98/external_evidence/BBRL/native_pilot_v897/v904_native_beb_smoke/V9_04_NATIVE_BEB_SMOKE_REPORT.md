# AETHER v9.04 — Native BEB smoke and admission

**Classification:** `NATIVE_SINGLE_CONDITION_PLUMBING_SMOKE_ONLY`

## Executed condition
- Benchmark: GC
- Agent: `BEBAgent`
- Parameter: `beta=1.0`
- Offline seed: `904001`; run seed: `904002`
- Threads: 1
- Input experiment: `v895-GC-30mdp-safe.dat.zz`
- Native stages: offline agent creation, agent decompression, experiment execution, result decompression

All four native stages exited with code 0. The v8.94 parser and new v9.04 fail-closed admission validator accepted the result: 30 MDPs, 30 reward vectors, 250 rewards per vector, gamma 0.95, horizon 250, safe simulations true, and zero trailing bytes. The native-reported experiment elapsed field is 115.7109375 seconds; this is the serialized BBRL experiment field, not an independently sampled wall-clock or resource measurement.

## v9.04 task ledger (16 tasks)
1. Audited the documented `BEBAgent --beta` CLI contract.
2. Created a fresh isolated v9.04 working directory.
3. Copied native binaries without modifying upstream binaries.
4. Copied the exact 30-MDP safe GC experiment input.
5. Validated BEBAgent identity and exact parameter set.
6. Enforced numeric beta and a bounded validation range.
7. Executed native offline BEB agent creation.
8. Decompressed and verified the agent artifact.
9. Executed native BEB experiment run with one thread and safe simulations enabled.
10. Decompressed the native result artifact.
11. Parsed the native result with the existing BBRL parser.
12. Validated MDP count, reward-vector count, and terminal MDP index.
13. Validated reward lengths, gamma, horizon, safe-simulation flag, and trailing bytes.
14. Captured binary, input, agent, result, and log artifact hashes.
15. Implemented reusable fail-closed v9.04 admission logic and 21 tests.
16. Ran focused regression and Python compile checks; wrote status and continuation records.

## Validation
- New v9.04 tests: **21 passed**.
- Focused regression (`bbrl or fdm or budgeted_subprocess`): **434 passed, 910 deselected**.
- `compileall`: passed.
- Native stage exit codes: `0,0,0,0`.
- Admission: `true`.

## Interpretation boundary
This is a single-condition native plumbing smoke. It is not a matched BEB-versus-BFS3 comparison, a compute-normalized evaluation, a statistically powered experiment, or paper-level reproduction. Although the v9.03 BFS3 smoke used the same experiment file and beta=1.0 is recorded here, the runs used different seeds and are not admitted as a paired comparison. No comparative performance claim is made.

Historical v8.96 BEB pilot evidence, v9.02 RandomAgent smoke, and v9.03 BFS3 smoke remain preserved.
