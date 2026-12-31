# AETHER v6.87 — BAMCP and UCT Comparator Source Audit

**Date:** 4 December 2026  
**Base checkpoint:** v6.86  
**Scope:** `bamcp.py`, `bamcp_chain.py`, `uct_mcts.py`, existing resource adapters and comparator pipeline.

## Findings

### 1. Method identities must remain distinct

- `bamcp_search` is root-sampled BAMCP for the finite Beta–Bernoulli Arena. It samples one posterior model per root simulation and holds it fixed through that simulated episode. It requires `learning_rate=1`.
- `bamcp_chain_search` is a separate root-sampled BAMCP implementation for the delayed-commitment Chain Arena.
- `run_uct` is generic finite-horizon UCT over a supplied finite-state MDP (with an optional direct stochastic transition sampler).
- `PersistentUCT` is a stateful UCT sampler whose tree persists across calls.
- `run_hierarchical_ucb` / hierarchical UCB is a restricted development heuristic, not canonical UCT/MCTS and not a substitute for either BAMCP implementation.
- Generic finite-horizon UCT is not a canonical reproduction of the continuous-observation Gaussian metareasoning UCT/VOC baseline.

These distinctions are retained in adapter IDs, native work-unit labels and documentation.

### 2. Critical UCT backup defect

In both `run_uct` and `PersistentUCT.sample_return`, when a newly expanded child was encountered, the implementation formed `ret = edge_reward + gamma * rollout_return`. The reverse backup then added the same edge reward again. The transition reward was therefore double-counted on the newly expanded edge.

This was a correctness defect in action-value estimation. It was repaired in v6.88 by passing the child-return value into reverse backup and allowing the backup loop to add the edge reward exactly once. Deterministic two-step hand-calculation tests now verify the result.

### 3. Input and terminal-value validation gaps

- Generic UCT accepted booleans as integer horizon/simulation values because `bool` subclasses `int`.
- Direct UCT seed validation was delegated to NumPy rather than expressed as a stable API contract.
- Root-sampled BAMCP entry points did not reject non-integer simulation/horizon values with a deliberate validation error, and did not explicitly reject non-finite exploration values.
- Generic UCT rollout paths did not consistently validate terminal values for finiteness.

v6.88 adds strict integer/boolean checks, nonnegative seed validation, finite exploration checks for BAMCP and a shared finite terminal-value guard in UCT.

### 4. Existing instrumentation was not a complete pipeline

The v6.70 adapters `measure_bamcp_search` and `measure_uct_search` measure one planner call and return a single ResourceRecord. They preserve native counters but do not assemble setup, inference and scoring phases under the v6.80 sequential pipeline.

v6.88 adds a phase-aware search-call adapter. It records setup, planner inference and output/scoring assembly, and independently measures whole-call wall time.

### 5. Episode accounting must not be fabricated

A planner search invocation is not a completed environment evaluation episode. New wrappers deliberately leave `test_episodes=None` and do not invent realized rewards. End-to-end policy evaluation remains the responsibility of the evaluation harness.

### 6. Provenance requirements

- Dataclass environment specifications can be serialized directly.
- Generic MDP adapters require an explicit stable `world_manifest`.
- Root state must be JSON-compatible so its identity can be included in the condition fingerprint.
- Planner seed and search configuration are included in the context hashes.

## Audit disposition

The critical UCT reward-backup defect and input/terminal validation gaps were repaired in v6.88. The phase-aware BAMCP/UCT search-call adapter was implemented and regression-tested. No scientific performance claims are made by this software audit.

## Historical evidence boundary

The repair changes generic UCT action-value estimates on newly expanded child edges. Previously generated pilot outputs are not rewritten or silently reclassified. Any future comparison that uses this implementation must be rerun under the applicable approved protocol; historical artifacts remain frozen with their original provenance.
