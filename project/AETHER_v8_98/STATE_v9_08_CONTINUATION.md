# AETHER Continuation State — v9.08

## Workspace
`/mnt/data/aether_v907/AETHER_v8_98`

## Active line
`current/v6.2`

## v9.08 evidence
- `external_evidence/BBRL/confirmatory_protocol_v908/`
- `V9_08_500_MDP_ALLOCATION_SCOPE_AUDIT.json`
- `V9_08_CONFIRMATORY_MATRIX.json`
- `V9_08_500_MDP_EXPERIMENT_VALIDATION.json`
- `V9_08_NATIVE_500_MDP_RANDOM_SMOKE.json`
- `data/experiments/v908-{GC,GDL,Grid}-500mdp-safe.dat[.zz]`
- `data/results/v908-random-GC-500mdp.dat[.zz]`
- Native logs and SHA-256 manifests under the same directory.

## Code
- `current/v6.2/src/aether_v6/bbrl_statistics_v908.py`
- `current/v6.2/tests/test_bbrl_statistics_v908.py`

## Key scientific state
- 500 MDPs per experiment is supported by the reference Lua configs and v8.94 reconstruction; distinguish this numeric setting from article prose, which defines N generically.
- Matrix has 12 planned conditions (3 environments × 2 algorithms × 2 priors), 500 MDPs each.
- GC/GDL/Grid test experiment files are shared within each algorithm's accurate/inaccurate prior pair.
- Native RandomAgent GC 500-MDP smoke is infrastructure-only.
- No BEB/BFS3 confirmatory run is claimed.
- S3 variance/SD notation and one-sided direction ambiguity remain open.
- GAP-06 and F6 remain open.

## Next version
v9.09: robustness and sensitivity checks; finalize sensitivity policy and prepare a gated confirmatory execution sequence.
