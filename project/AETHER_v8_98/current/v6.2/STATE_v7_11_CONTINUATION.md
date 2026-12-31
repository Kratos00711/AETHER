# AETHER v7.11 — Continuation State

Active branch: `current/v6.2`  
Latest checkpoint: v7.11  
Base checkpoint: corrected v7.08.1 with historical Track A Git metadata restored

## Completed
- Spawn parity individually verified for Bayesian bandit, VOC, BMPS, BAMCP Arena, BAMCP Chain, generic finite-horizon UCT, Exact DP, and DQN CPU explicit variant.
- DQN spawn worker uses a serializable `DQNWorkerSpec` and constructs the agent in-child; checkpoint load/save lifecycle phases remain measured.
- Comparator eligibility matrix documents distinct objectives, native units and limitations.
- Full suite completed at main batch revision: 545 passed, 4 warnings, 123.42 seconds. One final DQN worker-spec validation test was then added; focused spawn/isolation suite passed 13/13, but the final 546-test revision did not complete a full rerun.
- Historical Track A Git directory and unreachable objects retained.
- Full workspace archive compared against corrected v7.08.1: no prior non-cache paths missing.

## Open limitations
- GPU/CUDA DQN spawn and determinism unverified.
- Heterogeneous native units are not a common scalar budget.
- BMPS shortlist budget wording ambiguity remains.
- UCT generic MDP search is not canonical Gaussian metareasoning reproduction.
- Sampled resource metrics remain approximate; parity is not resource parity.
- No confirmatory seeds, benchmark-scale/confirmatory experiments, tuning or gate promotion.

## Next connected batch
1. Audit full lifecycle phase completeness across each family, not only spawn output parity.
2. Add objective-level shared evaluation harness where the environment/estimand is genuinely common; otherwise explicitly classify cross-family comparisons as ineligible.
3. Strengthen worker result envelope with schema/version, configuration digest, and output payload checksum.
4. Add repeated-run determinism checks for each family under spawn.
5. Review resource sampler bias and phase-boundary overhead before proposing matched-budget experiments.

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
