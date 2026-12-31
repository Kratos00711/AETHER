# AETHER v6.97–v6.99 — DQN Persistence and Resource-Fairness Audit

**Date:** 4 December 2026  
**Base:** v6.96  
**Active branch:** `current/v6.2`

## Scope

This connected batch addressed three software/instrumentation questions: durable DQN checkpoint persistence; hardening and revalidation of the isolated-process resource harness; and explicit comparability checks for CPU/RSS/GPU measurement provenance. It did not run new scientific experiments or promote any research gate.

## v6.97 — Atomic DQN disk checkpointing

Added `BernoulliMetaDQN.save_checkpoint(path)` and `load_checkpoint_file(path)`.

- Saves a complete in-memory schema-v2 checkpoint to a temporary file in the destination directory.
- Flushes and fsyncs the temporary file, atomically replaces the destination with `os.replace`, and attempts a POSIX directory fsync.
- Cleans temporary files on failure; a simulated write failure confirmed that a pre-existing destination artifact remains intact.
- Restores through `torch.load(..., map_location=self.device, weights_only=False)` and then applies the existing strict checkpoint validation.
- Missing files and corrupt/unreadable files fail explicitly.
- CPU disk round-trip plus continued training matched the uninterrupted route for model weights, target weights, replay contents and counters in the tested fixture.

**Security/device boundary:** PyTorch serialization uses pickle semantics for optimizer and NumPy RNG state. Only load checkpoints from trusted sources. `map_location` supports loading tensor storage to the configured device, but this does not establish cross-device bitwise determinism, CUDA continuation parity, or GPU RNG reproducibility. The DQN implementation remains an explicit variant, not author-code reproduction. The checkpoint API does not itself include the checkpoint serialization interval in the existing comparator lifecycle measurements.

## v6.98 — Isolated resource harness hardening and revalidation

- Added finite-value validation for timeout and sample-interval controls; NaN and infinity are rejected.
- Re-ran the isolated harness's targeted timeout and process-descendant cleanup tests successfully.
- Existing semantics remain explicit: parent wall time includes worker startup; `RUSAGE_CHILDREN` CPU is labelled direct-child CPU, not process-tree CPU; sampled RSS is a sampled process-tree sum when psutil is available; fallback `ru_maxrss` is direct-child high-water RSS; GPU values are sampled NVML allocations for matching PIDs.
- The previously reported long combined isolated-harness timeout was not reproduced by the targeted 8-test harness run (12.04 seconds), but this does not prove the cause of the earlier timeout is resolved. Full integrated suite remains unverified.

No process-tree CPU aggregator or OS-exact peak RSS/GPU high-water monitor was introduced. Detached descendants remain outside the process-group cleanup guarantee.

## v6.99 — Resource measurement provenance parity

Extended `ResourceRecord` with optional `cpu_measurement_method`, `rss_measurement_method`, and `gpu_measurement_method`. The isolated measurement adapter populates these fields from the actual measurement backend.

`audit_matched_comparison` now fails closed when a requested CPU, RSS, or GPU numeric comparison has missing provenance or methods use different measurement methods. The comparison report includes per-method measurement provenance. This prevents silently treating sampled process-tree RSS as equivalent to direct-child fallback RSS, or comparing CPU/GPU values with different scopes.

Existing synthetic parity fixtures were updated to state their measurement methods explicitly. This change tightens the preflight contract; it does not create measurements for methods that have not been run through the isolated harness.

## Validation

- Combined regression batch across DQN checkpointing, DQN/Exact-DP pipeline, isolated resource harness, resource sampling, resource accounting, BMPS pipeline, common comparator pipeline, pipeline assembly, bootstrap, bandit, VOC, BAMCP/UCT and Exact-DP references: **138 passed**.
- Additional focused batch (DQN checkpointing/pipeline, isolated harness, resource sampling/accounting, BMPS/common pipeline, bandit/VOC/BAMCP/UCT): **110 passed**.
- Isolated resource-harness module: **8 passed**.
- Python compileall: passed for `src`, `tests`, `experiments`.
- Python AST parse: to be recorded in checkpoint status after final manifest pass.
- JSON parse: to be recorded in checkpoint status after final manifest pass.
- Full integrated suite: **NOT RUN / NOT VERIFIED**.

The 138-test batch is the broadest reported selected suite for this checkpoint; overlapping batches must not be summed as unique tests. One existing sklearn GP convergence warning remains in the broader project test environment when that path is exercised; it is not a test failure.

## Scientific and evidence boundary

No confirmatory seeds, benchmark-scale runs, publication-confirmatory runs, tuning campaign, or gate promotion were performed. Exact-DP horizon-25 feasibility remains unmeasured. DQN remains an explicit implementation variant. CPU/RSS/GPU parity is only eligible for review when method provenance matches and all requested measurements exist; numeric resource parity and scientific objective parity are not established by these software tests.

Gate status unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.

## Next work

1. Run the full integrated suite in a controlled environment and diagnose the historical isolated-harness timeout if it recurs.
2. Add a process-tree CPU measurement method with explicit semantics, or keep CPU as direct-child-only and require matching provenance.
3. Ensure every comparator family uses the same isolated measurement boundary before claiming resource parity.
4. Include setup, checkpoint I/O and scoring in full lifecycle timing where they are part of the declared comparison objective.
5. Keep horizon-25 Exact-DP feasibility and GPU DQN continuation as open engineering questions until measured.
