# AETHER v6.96 Continuation State

- Active branch: `current/v6.2`.
- Base checkpoint: v6.93 full integrated workspace.
- Current checkpoint: v6.96; v6.94, v6.95 and v6.96 were completed as one connected batch.
- Exact DP: explicit memo table and in-progress reservation set enforce `max_states` across recursive frames; cap overflow fails closed. Independent recursive oracle tests cover small cases. Root optimal action is exposed as arm index or STOP; STOP wins exact ties.
- Exact DP rejects booleans in mixed Beta-state vectors and in computation cost.
- DQN: schema-v2 checkpoint stores online/target weights, optimizer, replay, NumPy RNG, counters, loss history and in-flight episode state. `load_checkpoint` validates compatibility and content. Training may continue across calls without restarting the current episode; cost cannot change mid-episode.
- DQN per-call `steps_executed` is separated from `training_steps_total`, preventing cumulative training steps from being re-recorded as new phase work.
- Deterministic CPU split-run (13 steps + checkpoint/restore + 24 steps) matched an uninterrupted 37-step run for model weights, replay and counters.
- Selected suite: 164 passed, 1 existing sklearn GP convergence warning. Compileall passed; AST 176 files and JSON 1,266 files, zero parse errors.
- Full integrated suite NOT RUN / NOT VERIFIED. Prior isolated resource-harness timeout remains NOT VERIFIED.
- Exact-DP horizon-25 feasibility remains unmeasured. DQN is an explicit implementation variant, not author-code reproduction. Atomic disk checkpointing, CUDA RNG, cross-device and GPU bitwise determinism are not established. Process-tree resource parity remains pending.
- No confirmatory or benchmark-scale runs, no tuning campaign, no gate promotion.
- Gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
- Next: inspect DQN atomic checkpoint persistence and device semantics; resolve isolated resource-harness timeout; run process-isolated CPU/RSS accounting; then audit cross-method objective/resource comparability before any authorized fresh experiments.
- Preserve all historical/frozen evidence and prior checkpoints.
