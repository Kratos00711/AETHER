# AETHER v6.92–v6.93 — Exact-DP and DQN Audit / Pipeline Integration

**Date:** 4 December 2026  
**Base:** v6.91  
**Active branch:** `current/v6.2`

## Scope

This connected batch audits the existing Bernoulli metalevel exact dynamic program and the explicit DQN implementation, adds fail-closed execution controls, and connects their real calls to the v6.80 comparator pipeline. It does not run benchmark-scale or confirmatory experiments.

## v6.92 — Exact-DP audit and decision-pipeline integration

### Findings

- `exact_meta_dp` is an exact finite-horizon dynamic program over independent Beta-Bernoulli arm-count states. Its horizon convention is `h` total metalevel actions, with at most `h-1` computations and a terminal STOP value.
- The returned memoized-state count is a solver-work counter, not an environment episode count or policy inference-action count.
- The existing analytical feasibility report correctly derives the reachable count-state upper bound as `C(n + 2k, 2k)` for at most `n` Bernoulli observations across `k` arms. Its horizon-25 memory/runtime projections remain linear extrapolations from one small probe, not measured guarantees.
- The solver previously had no caller-supplied state cap. A large horizon/arm combination could therefore expand a very large cache without an explicit fail-closed work limit.

### Changes

- Added optional `max_states` to `exact_meta_dp`. It must be a positive integer or `None`; booleans are rejected. Exceeding the cap raises `RuntimeError` rather than returning an approximation.
- Added cache hit/miss counts and the declared cap to the solver result while preserving existing `value`, `states`, `max_computations`, and `total_horizon` fields.
- Added `run_exact_dp_decision_pipeline` in `src/aether_v6/advanced_baseline_pipeline_v692_v693.py`.
- The adapter records `dp_states_expanded` and `exact_dp_memoized_states`; it deliberately leaves `test_episodes=None` and `inference_actions=0`, because one solver call is not a completed environment episode or a policy decision.

## v6.93 — DQN lifecycle instrumentation and hardening

### Fidelity boundary

The DQN is an explicit vanilla replay-based implementation variant. The paper-reported training-step count is not enough to establish author-code fidelity for network, optimizer, replay, target-update, exploration, or other implementation settings. This work does not claim an exact reproduction of the authors' DQN.

### Changes

- Added `run_dqn_lifecycle_pipeline`, which separately times the actual DQN training and held-out evaluation calls using the common v6.80 pipeline.
- Training records actual `training_env_steps` and completed training episodes.
- Held-out evaluation records requested `test_episodes` and inference decisions as `sum(computations) + one STOP per episode`.
- Training environment steps and held-out inference decisions are intentionally not combined into one native-work count: they are different units. The assembled record's native unit/count is attached to the evaluation phase only; training steps remain in their dedicated field.
- Bound the DQN agent seed to `ExecutionContext.algorithm_seed` and validate the held-out RNG recipe/episode-count manifest before execution.
- Hardened DQN config validation for boolean gamma/gradient clipping and evaluation seed/cost/episode inputs.
- DQN network initialization now uses a forked PyTorch CPU RNG context so constructing an agent does not perturb the caller's global CPU RNG state.

### Lifecycle limitation

The wrapper measures training and evaluation of an already-constructed agent. Model construction, dependency loading, device initialization, and checkpoint serialization are outside the measured phases. Peak RSS/GPU memory and direct-child/process-tree resource use remain unmeasured. DQN checkpoint export exists, but a complete resumable checkpoint including optimizer/replay/RNG state was not implemented in this batch.

## Validation

Selected regression suite:

- **167 passed**, 1 existing sklearn Gaussian-process convergence warning.
- Covered exact-DP inputs/state cap, DQN config and evaluation validation, DQN RNG isolation, exact-DP solver instrumentation, DQN training/evaluation phase separation, BMPS, comparator assembly, bandit, VOC, BAMCP and UCT pipeline regressions.
- `compileall`: passed for `src`, `tests`, and `experiments`.
- Python AST: 175 files parsed, 0 errors.
- JSON: 1,266 files parsed, 0 errors.

The full integrated suite was not run to completion. The isolated resource-harness timeout recorded in prior checkpoints remains NOT VERIFIED. No benchmark-scale, confirmatory, publication-confirmatory, or tuning campaign was run.

## Scientific and gate status

No gate is promoted. Status remains: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

The exact-DP and DQN integrations are development-level instrumentation, not evidence of matched resource parity or scientific superiority. Exact-DP horizon-25 feasibility is not established by the small probe. DQN remains an explicit implementation variant rather than verified author-code reproduction.

## Next batch

1. Adversarially audit exact-DP action selection and state-cap boundary behavior across arm counts/horizons.
2. Add a process-isolated resource harness for exact DP/DQN where supported, retaining explicit RSS/GPU limitations when unavailable.
3. Audit DQN resumability and deterministic continuation before any long training run.
4. Only after the applicable gates and protocols authorize it, consider matched-budget development comparisons.
