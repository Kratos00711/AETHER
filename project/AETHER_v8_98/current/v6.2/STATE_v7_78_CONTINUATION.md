# AETHER v7.78 Continuation State

Continue from the complete v7.78 workspace on `current/v6.2`.

## Active state
- Parent v7.73; current v7.78.
- New module: `src/aether_v6/bayes_rl_reference_baselines_v774.py`.
- Adapter: `src/aether_v6/bayes_rl_double_loop_adapter_v775.py`.
- Registry: `src/aether_v6/bayes_rl_benchmark_registry_v778.py`.
- Test: `tests/test_bayes_rl_reference_baselines_v774_v778.py`.
- Smoke: `experiments/run_bayes_rl_baseline_smoke_v778.py`.
- Smoke output: `results/dev/bayes_rl_baseline_smoke_v778.json`.
- Detailed amendment: `docs/AETHER_v7_74_to_v7_78_BEB_SBOSS_BFS3.md`.

## Important claims boundary
- BEB implementation is Kolter–Ng Eq. (1), not BBRL's transition-specific Algorithm 11 variant.
- SBOSS and BFS3 are bounded independent Python pseudocode ports, not author C++ parity.
- No C++ source checkout was available; source metadata only was inspected.
- BBRL FDM benchmark and Guez fixed BAMCP domains are separate protocols.
- Sparse prior exact support-size hyperprior remains unknown; do not claim Grid5/Grid10/Maze comparator eligibility.
- Development smoke is one-seed/100-step and not matched-budget or confirmatory.

## Next work
1. If GitHub connector is connected, inspect exact public repositories: `acguez/bamcp` and `mcastron/BBRL`; pin commit SHA and audit source configuration. Do not copy GPL code without preserving license requirements.
2. Reproduce BBRL FDM tasks and accurate/inaccurate prior protocol separately.
3. Implement BBRL's transition-specific BEB as a separate named variant only after resolving its count/prior semantics.
4. Run Guez Double-loop full-horizon development sweep across multiple independent development seeds, not confirmatory seeds.
5. Recover exact sparse prior hyperprior and author source semantics before Grid5/Grid10/Maze comparator runs.

No confirmatory experiments or seed generation until the research gates and preregistration conditions are satisfied. Keep Track B v4 and historical evidence frozen. Do not draft the paper unless explicitly asked.
