# Static/Dynamic VOC source audit — v6.5

**Date:** 2026-12-01  
**Classification:** development-only source audit and numerical hardening  
**Reference:** Sezener & Dayan (2020), *Static and Dynamic Values of Computation in MCTS*  
**Gate:** G4 remains OPEN / NOT PASSED

## Reference-level interpretation

The reference distinguishes a static value function, which backs up posterior expected values, from a dynamic value function, which takes posterior expectations after recursively applying the maximum operator. Dynamic values therefore account for the possibility that later computations change which action is preferred. The paper defines VOC as the expected change in the selected root value after a candidate computation, for a chosen static or dynamic value function.

The current AETHER implementation is deliberately narrower: a deterministic root-to-leaf partition with independent Gaussian leaf posteriors and Gaussian observation noise. It is not a full reproduction of the paper's general MCTS search-graph setting.

## Findings and repairs

1. `static_root_values` uses the maximum posterior mean within each root group, matching the static value in this deterministic tree special case.
2. `dynamic_root_values` estimates the posterior expected maximum leaf value within each group by Monte Carlo.
3. `voc` conditions the selected leaf's Gaussian posterior on a hypothetical noisy observation and computes the expected change in the maximum root-group value. Dynamic VOC uses nested Monte Carlo for the within-group expected maximum.
4. The prior implementation clipped negative finite-sample VOC estimates to zero. Since the population VOC is nonnegative but finite Monte Carlo estimates can be negative, this introduced upward bias near zero. v6.5 preserves raw estimates.
5. Added `voc_diagnostics`, which repeats the full estimator with independent seeds and reports replicate standard error, retaining raw estimates. This captures outer and nested estimator variability at the replicate level.
6. Added an explicit `stop_on_nonpositive` option to `run`. The paper-style stopping rule is now available. The default remains fixed-budget for the existing matched-computation pilot; this is intentional and must not be mistaken for paper-style stopping.
7. Existing arbitrary-root-group support is retained.

## Remaining gaps

- Dynamic VOC has not yet been validated against a complete deterministic numerical reference table from the paper or an independently coded high-accuracy integral.
- The nested-MC inner sample cap and outer sample budget need convergence curves and bias/variance characterization.
- The deterministic independent-Gaussian tree is a restricted special case; it does not reproduce the paper's correlated leaf priors, stochastic transitions, rollout closures, or general search-graph dependencies.
- The fixed-budget pilot intentionally does not use the stopping option; stopping-policy comparisons need a separate protocol and matched accounting of actual computation counts.
- Wall-clock overhead, including repeated inner Monte Carlo and diagnostic replicates, remains to be measured.

## Gate decision

**G4 remains OPEN / NOT PASSED.** v6.5 removes a known finite-sample clipping bias and makes estimator uncertainty observable. It does not establish full Dynamic VOC baseline fidelity or performance parity.

## Reproduction

```bash
PYTHONPATH=src python -m pytest -q tests/test_voc_mc_untruncated_v65.py
./run_tests.sh
```

## Primary reference

Sezener, E., & Dayan, P. (2020). *Static and Dynamic Values of Computation in MCTS*. Proceedings of UAI 2020, PMLR 124, 31–40.
https://proceedings.mlr.press/v124/sezener20a.html
