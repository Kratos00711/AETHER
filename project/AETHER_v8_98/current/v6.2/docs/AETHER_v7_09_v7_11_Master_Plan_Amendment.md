# Master Plan Amendment — v7.09–v7.11

This amendment records infrastructure evidence only; it does not alter the AETHER research question, registered hypotheses, confirmatory protocol, or G0–G6 criteria.

## Spawn-isolation acceptance status

All registered comparator-family adapters now have direct-versus-spawn development-fixture parity coverage: Bayesian bandit, VOC, BMPS, BAMCP Arena, BAMCP Chain, generic finite-horizon UCT, Exact DP, and DQN CPU explicit variant. DQN now uses a serializable worker specification and constructs the PyTorch agent in the child process. GPU/CUDA execution is expressly unsupported by this worker until separately validated.

## Scientific comparison boundary

Process-boundary parity is not cross-method scientific comparability. The families have different objective/episode semantics and heterogeneous native work units. A future matched-resource protocol must define a common estimand and held-out evaluation contract, preserve native method-specific caps, and separately account for lifecycle phases and measurement provenance. Do not aggregate or rank heterogeneous native counts as if they were the same unit.

## Test and preservation standard

The full software test suite completed at the main v7.11 batch revision: 545 passed, 4 warnings. A final validation-only DQN worker-spec test was added afterward; its focused suite passed, but the final 546-test revision did not complete a full rerun. The corrected v7.08.1 workspace is the preservation baseline. Release archives must be path supersets of the prior full archive except explicitly classified disposable caches; Git metadata and unreachable objects must be preserved, not pruned. Workspace manifests must be generated from and re-verified against the actual release archive.

No benchmark-scale or confirmatory experiments, new confirmatory seeds, tuning campaign, independent review, or gate promotion is authorized by this amendment.
