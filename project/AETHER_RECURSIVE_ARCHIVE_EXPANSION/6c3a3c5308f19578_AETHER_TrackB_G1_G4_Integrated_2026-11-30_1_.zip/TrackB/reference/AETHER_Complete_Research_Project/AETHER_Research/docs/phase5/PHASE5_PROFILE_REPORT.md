# P5 allocator profiling and optimisation record

**Date:** 28 November 2026  
**Environment:** CPython 3.13.5, Linux x86_64, 5 logical CPUs  
**Configuration:** batch size 4, `n_models=256`, `mc_samples=32`, budget `8 × N` simulations  
**Method:** `cProfile` plus `perf_counter`, one profiled allocation call per N

## Before/after profile

Both versions were measured in the same runtime environment with five
unprofiled repetitions per N. The before version was loaded from the previous
integrated archive (allocator SHA-256 `5a47c5f3a98727ccb4290ae2ebe9b67fd269f16873c2e59c26d533b3c2ddcc62`);
the after version is the current source. The workloads are not identical: the
revised version uses the P4-matched 256-model decomposition and refreshes CRR
after every batch, while the original pilot used 64 models and held CRR fixed.
The timing comparison is therefore an indicative end-to-end improvement
despite the more complete revised computation, not a controlled microbenchmark.
These are local profile observations, not a claim about other machines.

| N | Before (s) | After (s) | Speed-up | Before `_index` calls | After `_index` calls |
|---:|---:|---:|---:|---:|---:|
| 64 | 0.3775 | 0.1189 | 3.17× | 256 | 192 |
| 256 | 1.2655 | 0.4564 | 2.77× | 1,024 | 768 |

## Changes

1. **Heap-entry action reuse.** The action and index are computed before an
   agent enters the heap. Its rollout values and counts do not change while it
   waits, so the popped entry can execute the cached action. This removes a
   duplicate KG evaluation before each dispatched batch and reduced index
   evaluations by 25% in the measured cases.
2. **KG scalar reduction.** The expected improvement calculation now uses
   `max(best_other_action_value, updated_candidate_value)` directly instead of
   allocating a full candidate-value matrix for every action. The posterior
   mean is computed once per action-selection call rather than once per action.
   The mathematical KG expression is unchanged.
3. **Vectorised decomposition rollouts.** The independent rollout replicates
   are sampled and reduced as arrays instead of nested Python loops. The EVPI
   and finite-rollout regret estimands are unchanged. The random stream differs
   from the previous loop implementation, but remains deterministic for a
   fixed seed and statistically samples the same posterior-predictive model.
4. **Dynamic CRR refresh.** The allocator now recomputes EVPI, finite-rollout
   regret and CRR after each allocated batch at the current per-agent rollout
   count, matching the P4 local THINK calculation. The earlier fixed-CRR version
   was inconsistent with P4 and its pilot results are excluded from the revised
   experiment.
5. **Hard-budget correction.** Budget-constrained allocation now spends every
   available full batch even when a sampled KG index is zero. The P4 local
   adaptive equal-share baseline likewise consumes its exact assigned share
   when used in the controlled-budget comparison. Both P5 adaptive methods use
   the same configured KG Monte-Carlo sample count. Cost-penalised stopping is
   unchanged.

## Profile hotspots after optimisation

At N=256, the revised median unprofiled call took approximately 0.456 s
across five repeats; the cProfile-instrumented call took approximately 0.698 s.
The previous archive measured 1.265 s unprofiled and 1.836 s under cProfile.
KG evaluation and the now-per-batch CRR/decomposition refresh account for most
remaining runtime. The heap itself was not the dominant cost. Further
optimisation should therefore target the KG Monte-Carlo calculation and
decomposition sampling, not replace the research index with an unrelated
heuristic.

## Reproduction

Run from the repository root:

```bash
python scripts/profile_phase5_allocator.py
```

The script writes `results/phase5/P5_ALLOCATOR_PROFILE.json`, including the
runtime environment, repeated timing summary and top cumulative-time profile
entries for N=64 and N=256.

## Interpretation limits

- The speed-up is local to this execution environment and configuration.
- The vectorised decomposition uses a different random-number sequence from
  the earlier version; historical pilot outcomes are not bitwise comparable.
- Optimisation does not establish lower regret or scientific superiority.
- Equal-wall-clock quality is measured separately in
  `run_phase5_equal_wallclock.py`.
