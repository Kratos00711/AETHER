# G5 power analysis (development-only feasibility)

## Available paired-variance diagnostic
The held-out development root-cluster differences from `results/trackB/dev/g1_root_sampled_mcts_v1.json` for MCTS versus depth-1 expectimax have mean improvement -0.018684 and sample SD 0.044983 across 32 roots. For a one-sided alpha=.05 test, 80% power, and a true improvement equal to the fixed practical margin 0.02, the normal-approximation paired sample-size calculation is:

`n = ((z_0.95 + z_0.80) * SD / 0.02)^2 = 31.28`, rounded up to **32 independent root clusters**.

This is only a planning approximation. It assumes the observed SD is transportable, independent root clusters, approximately normal paired differences, and no multiplicity adjustment. It does not demonstrate that the method's true effect is positive; the observed mean is negative and G1 failed.

## Runtime microbenchmark
`results/trackB/dev/g5_runtime_microbenchmark.json` records 40 warmed single-agent H=6 calls at 32 MCTS simulations per decision on CPython 3.13.5/Linux x86_64:
- Planner median: 0.001000 s; p95: 0.002069 s.
- Environment stepping + JSON history logging median: 0.0000296 s.
- Approximate combined median: 0.001029 s.

This excludes multi-agent allocation, full-trajectory policy evaluation, checkpoint I/O, analysis, and external benchmark costs. It cannot support a full confirmatory runtime projection.

## G5 ruling
**NOT PASSED / not eligible for freeze.** The primary stopping/allocator methods are not finalized, G1 failed, G3 has no demonstrated headroom, G4 parity is incomplete, and the measured microbenchmark does not cover the complete workload. The nominal 32-root calculation is not a substitute for an end-to-end power simulation under the final design.
