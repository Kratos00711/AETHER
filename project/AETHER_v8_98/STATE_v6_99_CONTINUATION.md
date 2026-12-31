# AETHER v6.99 — Continuation State

Active branch: `current/v6.2`  
Latest checkpoint: v6.99  
Base checkpoint: v6.96

## Completed

- DQN schema-v2 checkpoints now have atomic disk save/restore methods.
- CPU disk restore and continued training match uninterrupted execution on the tested fixture.
- Simulated checkpoint write failure preserves the previous destination file.
- Isolated harness rejects nonfinite timeout and sample interval values.
- Resource records carry CPU/RSS/GPU measurement-method provenance; matched comparisons reject missing/mismatched scopes when those resource fields are requested.
- Selected broad regression batch: 138 passed; isolated harness module: 8 passed.
- Compileall passed; AST 179 files and JSON 1,270 files parsed without errors.

## Open limitations

- Full integrated suite NOT VERIFIED.
- Historical isolated-harness long-suite timeout not proven resolved by targeted module pass.
- DQN checkpoint serialization uses pickle; only trusted files may be loaded.
- Cross-device/GPU bitwise resume and GPU RNG parity not established.
- DQN checkpoint I/O/setup are not yet part of lifecycle resource timing.
- CPU remains direct-child-only; RSS is sampled process-tree sum when psutil exists, otherwise direct-child fallback; GPU is sampled NVML matching-PID allocation.
- Exact-DP horizon-25 feasibility remains unmeasured.
- DQN is not author-code reproduction.

## Gates — unchanged

G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.

## Next connected batch recommendation: v7.00 onward

1. Controlled full-suite execution and timeout diagnosis.
2. Process-tree CPU measurement or explicit CPU direct-child-only comparison contract.
3. Integrate isolated measurement boundary across every comparator family.
4. Include setup/checkpoint I/O/scoring in lifecycle timing where applicable.
5. Evaluate whether matched resource vectors and matched decision objectives are actually comparable before any confirmatory protocol.

No confirmatory seeds or gate promotion are authorized by this checkpoint.
