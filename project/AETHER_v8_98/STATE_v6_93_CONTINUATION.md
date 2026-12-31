# AETHER v6.93 Continuation State

- Active branch: `current/v6.2`.
- Base checkpoint: v6.91.
- Current checkpoint: v6.93; v6.92 and v6.93 were completed as one connected batch.
- Exact DP now has an optional positive-integer `max_states` cap; exceeding it fails closed, never returns an approximation. Result reports cache hits/misses while preserving existing result fields.
- `run_exact_dp_decision_pipeline` records one solver call as inference work with memoized DP states; it does not invent environment episodes or inference actions.
- `run_dqn_lifecycle_pipeline` separately measures training and held-out evaluation. Training environment steps and test inference decisions are distinct counters/units.
- DQN context binds training seed and evaluation RNG recipe manifest. DQN config/evaluation validation hardened; constructor isolates global CPU PyTorch RNG state.
- Selected suite: 167 passed, 1 existing sklearn GP convergence warning. Compileall passed; AST 175 files, JSON 1,266 files, zero parse errors.
- Full integrated suite NOT RUN / NOT VERIFIED. Prior isolated resource-harness timeout remains NOT VERIFIED.
- Exact-DP horizon-25 feasibility remains unmeasured. DQN is an explicit variant, not author-code reproduction. Model setup/checkpoint serialization and peak RSS/GPU are outside measured phases.
- No confirmatory or benchmark-scale runs, no tuning campaign, no gate promotion.
- Gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
- Next: audit exact-DP action policy/state cap boundaries; harden DQN resumable checkpoint semantics; add process-isolated resource measurements where supported; then review remaining comparator parity gaps.
- Preserve all historical/frozen evidence and prior checkpoints.
