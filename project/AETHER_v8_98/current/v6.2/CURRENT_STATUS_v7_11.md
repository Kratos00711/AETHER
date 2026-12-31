# AETHER v7.11 — Current Status

**Latest checkpoint:** v7.11 (4 December 2026)  
**Base:** corrected v7.08.1 full workspace with historical Track A Git metadata restored  
**Active branch:** `current/v6.2`

## Completed in v7.09–v7.11

- Added direct-versus-spawn output/native-counter parity tests for VOC, BMPS, BAMCP Arena, BAMCP Chain, and generic finite-horizon UCT.
- Retained existing spawn parity tests for Bayesian bandit and Exact DP.
- Added a serializable `DQNWorkerSpec` and child-side CPU DQN construction/lifecycle worker; registry DQN route now uses this specification instead of passing a live agent.
- Verified DQN CPU direct-versus-spawn output/native-counter parity and checkpoint load/train/evaluate/save lifecycle phase accounting.
- Added a comparator eligibility matrix clarifying native-unit and objective differences.
- Repaired full-suite invocation by including project root in `PYTHONPATH`.
- Full integrated suite at the main batch revision: **545 passed, 4 warnings, 123.42 seconds**. A final validation-only hardening added one test; the focused spawn/isolation suite then passed **13/13**, but the final 546-test revision did not complete a full rerun and is marked full-suite NOT VERIFIED.
- Preserved the historical Track A `.git` repository and its unreachable Git objects; no pruning.

## Validation

- New spawn parity suite: 7 passed before final validation-only hardening; final spawn/isolation focused suite: 13 passed.
- Combined comparator/isolation regression set: 66 passed.
- Full suite at main batch revision: 545 passed, 4 warnings; final micro-revision full suite NOT VERIFIED.
- Python compilation: passed.
- AST/JSON checks and workspace/package manifests: see `WORKSPACE_SHA256SUMS_v7_11.json`, `PACKAGE_SHA256SUMS_v7_11.json`, and `WORKSPACE_MANIFEST_DELTA_v7_08_1_to_v7_11.json`.
- ZIP CRC integrity: passed.
- Corrected v7.08.1 path-superset check: no prior non-cache path missing.

## Comparator spawn parity

Verified for all registered families: Bayesian bandit, VOC, BMPS, BAMCP (Arena and Chain), generic finite-horizon UCT, Exact DP, and DQN CPU explicit variant. This is process-boundary parity on development fixtures, not proof of cross-method scientific comparability.

## Open limitations

- DQN GPU/CUDA spawn semantics and bitwise continuation remain unverified.
- Native work units remain heterogeneous; no scalarization across families.
- BMPS shortlist budget interpretation remains ambiguous.
- Generic finite-horizon UCT is not canonical continuous-observation Gaussian metareasoning UCT/VOC reproduction.
- Sampled process-tree CPU/RSS/GPU measurement remains approximate; output parity does not prove resource parity.
- No benchmark-scale or confirmatory experiments, no new confirmatory seeds, no tuning campaign, and no independent human review were added.

Gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

See `docs/review/AETHER_v7_09_v7_11_Spawn_Parity_and_Eligibility_Audit.md`.
