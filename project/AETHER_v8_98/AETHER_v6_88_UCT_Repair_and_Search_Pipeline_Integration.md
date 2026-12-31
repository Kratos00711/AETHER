# AETHER v6.88 — UCT Correctness Repair and BAMCP/UCT Pipeline Integration

**Date:** 4 December 2026  
**Base:** v6.87 audit  
**Active branch:** `current/v6.2`

## Implemented changes

### UCT reward backup repair

Both `run_uct` and `PersistentUCT.sample_return` now pass only the child rollout return into reverse backup. The visited edge reward is added once in the reverse backup. A deterministic two-step MDP with rewards 2 and 3 returns exactly 5 rather than the erroneous 7.

### Strict API validation

- `run_uct` rejects boolean/non-integer horizons and simulation budgets.
- `run_uct` rejects boolean, non-integer and negative seeds.
- `PersistentUCT` rejects negative seeds.
- Both root-sampled BAMCP variants validate positive integer simulation budgets and remaining horizon, nonnegative integer seeds, and finite nonnegative exploration coefficients.
- UCT terminal values are checked for finiteness in exact, rollout, terminal and persistent paths.

### Phase-aware search-call adapter

Added `src/aether_v6/search_pipeline_v687_v688.py`.

Public wrappers:
- `run_bamcp_search_pipeline(..., variant="arena")`
- `run_bamcp_search_pipeline(..., variant="chain")`
- `run_uct_search_pipeline(...)`

Each wrapper:
- uses the v6.80 canonical comparator pipeline;
- measures setup, inference and scoring phases;
- records `search_simulations`, `search_nodes_expanded`, native unit and native count;
- requires seed/context identity consistency;
- hashes the environment specification, root state and search configuration into condition provenance;
- requires an explicit world manifest for generic MDPs;
- leaves `test_episodes=None` because a planner call is not an environment test episode;
- does not scalarize BAMCP and UCT units into VOC computations or other method costs.

BAMCP and generic UCT remain separate method identities. Chain Arena is distinguished through its condition manifest and variant metadata.

## Important scope limitation

This is a planner-search-call pipeline, not a full multi-episode policy-evaluation pipeline. It does not claim realized reward, held-out test coverage, RSS/GPU parity or equal end-to-end policy performance. Existing `evaluate_episode` / `evaluate_chain_episode` remain separate evaluation paths and have not been replaced.

Hierarchical UCB remains a noncanonical development heuristic. Generic finite-horizon UCT remains distinct from the continuous-observation Gaussian metareasoning baseline.

No benchmark-scale, fresh confirmatory, or publication-confirmatory runs were launched.

## Historical evidence boundary

Existing pilot outputs generated before the reward-backup repair remain historical/frozen and are not retroactively corrected. Future UCT comparisons must use the repaired implementation and be rerun under the applicable authorized protocol. No confirmatory rerun is authorized by this software checkpoint.
