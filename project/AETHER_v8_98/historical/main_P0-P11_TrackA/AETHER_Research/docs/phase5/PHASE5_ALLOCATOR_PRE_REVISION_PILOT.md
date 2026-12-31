# AETHER P5 — Historical pre-revision development pilot

> **Superseded.** This two-seed, three-tick pilot used a fixed CRR estimate, a smaller KG Monte-Carlo sample count for the global allocator, and methods that could consume different actual simulation counts. It is retained for audit history only. Do not use these numbers as evidence for the revised P5 comparison. See `PHASE5_ALLOCATOR_DEV_REPORT.md` for the controlled-budget sustained study.

**Project:** AETHER  
**Framework:** TRIAGE — Think, Probe, or Act  
**Date:** 28 November 2026  
**Seed role:** development only; no test seeds used

## 1. Scope

This report covers the P5 shared-budget heap allocator and the four allocation
baselines required by Section 4.6 of the master plan. It uses the P4
CRR-discounted THINK index and Arena-N agents. This is a development pilot,
not a frozen confirmatory experiment.

- Agent counts: 4, 16, 64, 256
- Seeds per N: 2
- Ticks per run: 3
- Batch size: 4 simulations
- Tick budget: 8 × N simulations
- Methods: global_think_heap, equal_split, entropy_proportional, per_agent_adaptive_equal_share, round_robin
- Pairing: same scenario seed across all five methods at each N
- Per-agent decision-log rows: 7367

## 2. Mean results

Decision regret is the average per-decision gap against the known-policy
one-step oracle. Lower is better. Wall-clock is descriptive, measured with
`perf_counter` on the current execution environment; it is not an
equal-wall-clock experiment.

| N | Method | Mean decision regret ↓ | Mean simulations/run | Jain fairness | Mean wall-clock (s) |
|---:|---|---:|---:|---:|---:|
| 4 | global_think_heap | 1.1622 | 90.0 | 0.937 | 0.0430 |
| 4 | equal_split | 1.0063 | 96.0 | 1.000 | 0.0014 |
| 4 | entropy_proportional | 1.0063 | 96.0 | 1.000 | 0.0018 |
| 4 | per_agent_adaptive_equal_share | 1.0816 | 96.0 | 0.995 | 0.1103 |
| 4 | round_robin | 1.0063 | 96.0 | 1.000 | 0.0014 |
| 16 | global_think_heap | 0.9950 | 384.0 | 0.790 | 0.1841 |
| 16 | equal_split | 1.2785 | 384.0 | 0.988 | 0.0057 |
| 16 | entropy_proportional | 1.2830 | 384.0 | 0.988 | 0.0060 |
| 16 | per_agent_adaptive_equal_share | 1.0108 | 370.0 | 0.973 | 0.4219 |
| 16 | round_robin | 1.2872 | 384.0 | 0.991 | 0.0057 |
| 64 | global_think_heap | 0.9842 | 1420.0 | 0.708 | 0.6365 |
| 64 | equal_split | 1.1660 | 1536.0 | 0.992 | 0.0235 |
| 64 | entropy_proportional | 1.1725 | 1536.0 | 0.992 | 0.0270 |
| 64 | per_agent_adaptive_equal_share | 0.8876 | 1418.0 | 0.959 | 1.7818 |
| 64 | round_robin | 1.1560 | 1536.0 | 0.994 | 0.0197 |
| 256 | global_think_heap | 1.0075 | 6144.0 | 0.732 | 2.6573 |
| 256 | equal_split | 1.1706 | 6144.0 | 0.990 | 0.0777 |
| 256 | entropy_proportional | 1.1652 | 6144.0 | 0.990 | 0.0824 |
| 256 | per_agent_adaptive_equal_share | 1.0067 | 5730.0 | 0.960 | 6.9050 |
| 256 | round_robin | 1.1747 | 6144.0 | 0.991 | 0.0811 |

## 3. Paired development-seed differences

Difference is `global allocator regret − baseline regret`; negative favours
the global allocator. Each comparison has only two paired development runs.
These values are descriptive and are not suitable for a superiority claim.

| N | Baseline | Mean paired regret difference | Global lower-regret fraction | Mean simulation difference |
|---:|---|---:|---:|---:|
| 4 | equal_split | +0.1559 | 0.50 | -6.0 |
| 4 | entropy_proportional | +0.1559 | 0.50 | -6.0 |
| 4 | per_agent_adaptive_equal_share | +0.0806 | 0.50 | -6.0 |
| 4 | round_robin | +0.1559 | 0.50 | -6.0 |
| 16 | equal_split | -0.2836 | 1.00 | +0.0 |
| 16 | entropy_proportional | -0.2881 | 1.00 | +0.0 |
| 16 | per_agent_adaptive_equal_share | -0.0158 | 0.50 | +14.0 |
| 16 | round_robin | -0.2923 | 1.00 | +0.0 |
| 64 | equal_split | -0.1818 | 1.00 | -116.0 |
| 64 | entropy_proportional | -0.1883 | 1.00 | -116.0 |
| 64 | per_agent_adaptive_equal_share | +0.0965 | 0.00 | +2.0 |
| 64 | round_robin | -0.1718 | 0.50 | -116.0 |
| 256 | equal_split | -0.1631 | 1.00 | +0.0 |
| 256 | entropy_proportional | -0.1577 | 1.00 | +0.0 |
| 256 | per_agent_adaptive_equal_share | +0.0008 | 0.50 | +414.0 |
| 256 | round_robin | -0.1672 | 1.00 | +0.0 |

## 4. Interpretation

- The global allocator has lower mean decision regret than equal split,
  entropy-proportional and round-robin in the N=16, 64 and 256 pilot cells.
  It does not do so at N=4.
- It does **not** consistently beat per-agent adaptive allocation with equal
  local-VOC shares: the local method is better at N=64 and effectively tied
  at N=256 in this small pilot.
- The global allocator is less simulation-fair than fixed-share baselines
  because the heap intentionally directs extra batches toward higher
  CRR-discounted THINK indices. Minimum-batch service protects each agent
  when the tick budget can cover all minimum batches.
- Global heap bookkeeping and repeated KG evaluation are materially more
  expensive in wall-clock than the simple fixed-share baselines. The timing
  results are a warning, not an equal-wall-clock comparison; optimization is
  needed before any latency-efficiency claim.
- No confirmatory statistical claim is made: two seeds per N are far below
  the master plan's recommended sample sizes and confidence-interval goals.

## 5. Acceptance status

- **Implementation checks:** passed in the local regression suite.
- **Budget/deadline correctness:** unit-tested; hard budget is never exceeded,
  minimum service follows urgency/deadline ordering, and unserved agents have
  explicit fallback/deadline-miss records.
- **Dev-seed comparison:** measured. The result is mixed: positive against
  fixed allocation baselines for N≥16, but not consistently better than the
  per-agent adaptive baseline.
- **Research superiority gate:** not passed / not established.
- **Equal-wall-clock comparison:** not completed.
- **Frozen test-seed evaluation:** not started; preregistration remains
  unfrozen and test seeds remain untouched.

## 6. Reproducibility and provenance

- Config SHA-256: `94625bc72b3398554706dd2c5393d0c11d1f48595e057cb9c702dd67a9a5ca67`
- Python: `3.13.5`
- Platform: `Linux-6.18.57-x86_64-with-glibc2.41`
- CPU/architecture: `x86_64`
- Logical CPUs: `5`
- Commit: `UNAVAILABLE_NO_GIT_METADATA_IN_ARCHIVE`
- Package versions: `{"PyYAML": "6.0.3", "numpy": "2.3.5", "pytest": "9.0.2", "scipy": "1.17.0"}`
- Scenario seeds: `910012, 920019, 2110048, 2120055, 6910192, 6920199, 26110768, 26120775`

Each agent decision is logged with state, Q estimates, EVPI, R_comp, CRR,
raw and discounted THINK indices, simulations, batches, route reason, chosen
and executed action, latency, deadline status and fallback. ESS is null
because PROBE/importance sampling belongs to P6.

Exact run records and decision logs are in
`results/phase5/P5_ALLOCATOR_DEV_RESULTS.json`.

## 7. Next work

1. Profile and optimize repeated P4 KG-index calculation while preserving
   deterministic outputs and the exact P4 score definition.
2. Run larger development sweeps and sensitivity/ablation tests without
   touching frozen test seeds.
3. Add a separate equal-wall-clock comparison on pinned hardware.
4. Freeze the protocol only at P8, then run the confirmatory N sweep.
5. Report negative results if the allocator fails to beat equal split or
   per-agent adaptive allocation under preregistered metrics.
