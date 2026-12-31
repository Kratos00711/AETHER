# AETHER v9.03 — Native BFS3 smoke and admission

## Completed task ledger
1. Inspected v8.97 BFS3 pilot logs and v9.02 RandomAgent smoke artifacts without modifying either evidence set.
2. Restored the complete v9.02 workspace from its verified archive into a clean working directory.
3. Created a new isolated v9.03 native BFS3 smoke directory with independent data, logs, and output names.
4. Audited the BBRL-DDS manual for BFS3Agent parameter semantics and required CLI flags.
5. Implemented a reusable four-stage BFS3 command builder using the v9.01 protocol helpers.
6. Validated exact BFS3 parameter tuple K=1, C=2, D=15 in the generated offline-learning command.
7. Executed native BFS3 offline agent creation with a dedicated offline seed.
8. Executed native agent decompression and verified the uncompressed agent artifact exists.
9. Executed native GC experiment with a dedicated run seed, one thread, and safe simulations explicitly enabled.
10. Executed native result decompression and verified the uncompressed result artifact exists.
11. Reused the audited BBRL serialized-result parser to parse the native BFS3 output.
12. Added fail-closed checks for MDP count, reward-vector count, next-MDP index, reward lengths, gamma, horizon, safe-simulation flag, and trailing bytes.
13. Generated SHA-256 and byte-size records for both native binaries, inputs, agent outputs, result outputs, and stage logs.
14. Added a reusable v9.03 validation module and 14 focused unit tests covering admission and rejection cases.
15. Ran the focused BBRL/FDM/budgeted-subprocess regression suite: 413 passed, 910 deselected.
16. Wrote machine-readable and human-readable smoke reports with explicit interpretation limits and preserved historical evidence.

## Native result

- Condition: GC / BFS3Agent / K=1, C=2, D=15
- Offline seed: 903001; run seed: 903002; threads: 1
- Four native stages exited 0; no timeouts
- Admission: **PASS** on all nine structural checks
- Parsed: 30 MDPs, 30 reward vectors, 250 rewards/vector, gamma 0.95, horizon 250, safe simulations true, zero trailing bytes
- Result SHA-256: `22b03a820d610513f1ae8ba7a28817f5f81d4437076b2ce17944a7501974f36e`

## Scope boundary

This is a one-condition native plumbing smoke only. It does not establish algorithmic superiority, statistical significance, fair compute normalization, or full benchmark reproduction. Track A and all historical/frozen evidence remain unchanged.
