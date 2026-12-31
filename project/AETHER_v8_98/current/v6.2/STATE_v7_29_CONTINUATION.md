# AETHER v7.29 — Continuation State

Active branch: `current/v6.2`  
Latest checkpoint: v7.29  
Previous checkpoint: v7.28

## Completed
1. Whole-adapter callable isolation now uses spawn/cloudpickle rather than POSIX fork, with bounded callable/output/record payloads, live pipe draining, timeout cleanup, and full execution-context validation.
2. Contract propagation source tests cover bandit, VOC, BMPS custom lifecycle, BAMCP, UCT, Exact-DP, and DQN direct paths.
3. All 15 RNG-bearing scripts from the v7.28 inventory have source-level classifications and source hashes in `diagnostics/experiment_rng_source_review_v729.json`.
4. Heterogeneous native-unit simulation/joint-cap panels can only proceed with an explicit independently-reviewed converted-work record linked to the contract cost-model ID. Exact integer conversion is required; original native counters are retained.

## Next priorities
1. Complete the integrated test suite and fix any regressions without changing historical evidence.
2. Add real family-level direct-vs-spawn contract parity tests where lightweight deterministic fixtures are available; current v7.29 AST tests prove wiring only.
3. Independently inspect the conversion evidence/reviewer for any actual proposed heterogeneous panel; no generic conversion factors should be assumed.
4. Cross-platform spawn and GPU tests only where the runtime supports them; otherwise record unverified status.
5. Reassess G0–G6 only against existing evidence requirements.

## Boundaries
- Source review does not execute RNG scripts or authorize confirmatory runs.
- Spawn/cloudpickle does not imply CUDA determinism.
- Converted-work structural checks do not prove the conversion is scientifically valid.
- No confirmatory seeds, experiments, tuning, gate promotions, or paper drafting.
- Preserve P0–P11, Track A, Track B v1–v4; Track B v4 remains frozen.
