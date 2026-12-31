# AETHER continuation state — v8.08

Active development line: `current/v6.2`. Parent checkpoint: v8.04. Current checkpoint: v8.08.

## Latest implementation
- v8.05: `src/aether_v6/bayes_rl_reference_adapter_v805.py`; CLI `tools/run_bbrl_reference_request_v805.py`. Uses `bayes_rl_reference_baselines_v774.py`; this is independent Python reference execution, not upstream C++.
- v8.06: `src/aether_v6/bayes_rl_resource_accounting_v806.py`; CLI `tools/assess_bbrl_resource_budget_v806.py`. Post-hoc per-decision wall/CPU budgets; no hard timeout.
- v8.07: `src/aether_v6/bayes_rl_paired_panel_v807.py`; CLI `tools/analyze_bbrl_paired_panel_v807.py`. Paired multi-metric development panel and Holm adjustment.
- v8.08: `src/aether_v6/bayes_rl_reproduction_package_v808.py`; CLI `tools/build_bbrl_reproduction_manifest_v808.py`. Artifact hashes and manifest identity verification.

## Immediate next work
1. Obtain the upstream `mcastron/BBRL` source snapshot by immutable full commit SHA. Current blocker is local DNS resolution; public repo metadata alone is insufficient.
2. Verify GPL-2.0 license and preserve required notices before incorporating or modifying upstream code.
3. Inspect real C++ agent classes, factories, serialization, CLI parser and experiment timing. Specifically test the documented historical SBOSS `--delta` vs `--C` parser fix.
4. Map actual native request/response schema and method configuration to the v8.01 protocol without guessing.
5. Build only after source audit and admission; execute only after explicit source-code execution approval.
6. Compare native output with the independent Python references using matched fixtures; report discrepancies rather than silently patching either side.
7. Only after correctness, define matched computation/time budgets and preregistered development/confirmatory separation.

## Validation snapshot
- 44 new tests passed; focused Bayesian-RL suite: 204 passed in 5.95s.
- Full repository suite timed out at ~62%; not passed.
- CLI end-to-end synthetic workflow passed.
- Parent archive files: 4229; missing 0; modified 0.

## Non-negotiable limits
No source SHA, native binary, parity, confirmatory result or research-gate promotion is currently established. Keep P0–P11, Track A, frozen Track B evidence and prior checkpoint files unchanged.
