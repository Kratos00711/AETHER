# AETHER v6.67 — BMPS Horizon-25 Exact-DP Feasibility Audit

**Date:** 3 December 2026  
**Base:** complete v6.66 integrated workspace  
**Scope:** analytical state-count derivation and non-executing resource envelope for the paper's 25-total-action Bernoulli multi-option benchmark.

## Executive result

The exact reachable count-state cardinality for `k` independent Bernoulli arms and at most `n` computation outcomes is

\[
N(k,n)=\binom{n+2k}{2k}.
\]

Each computation increments exactly one of the `2k` success/failure counters. Every nonnegative counter vector whose total increment is at most `n` is reachable; the remaining-horizon coordinate is determined by that total and does not add an independent dimension.

At `h=25`, the implementation permits 24 computations. Exact state counts are:

| Arms | Exact count-state cardinality |
|---:|---:|
| 2 | 20,475 |
| 3 | 593,775 |
| 4 | 10,518,300 |
| 5 | 131,128,140 |

For `k=5`, this is 6,742 times the 19,448 states visited by the retained `h=8` probe.

## Resource envelope (not a measurement)

The retained v6.63 `k=5,h=8` probe reported 19,448 cached states, 3,570,872 bytes Python-traced peak allocation and 0.236648469 seconds. A purely linear extrapolation from that single point gives approximately:

- 24.08 GB (22.42 GiB) Python-traced allocation at `k=5,h=25`;
- 1,595.6 seconds (26.6 minutes) runtime.

These are **heuristic extrapolations, not measured resource requirements or guarantees**. `tracemalloc` is not process peak RSS and may omit native/process allocations. Runtime and memory per state can vary with interpreter, allocator, cache, recursion and hardware. The report deliberately does not execute the h=25 solver.

## Decision

Do not schedule the current recursive Python `lru_cache` exact DP at `k=5,h=25` as a routine benchmark oracle without a separately approved memory/time budget or a re-engineered solver. This does not establish that exact DP is mathematically impossible. It establishes that the current implementation's h=25 feasibility has not been demonstrated and that the exact state space is very large.

Potential future engineering routes, each requiring independent validation, include compact indexed arrays, layer-wise dynamic programming, symmetry reduction where mathematically valid, compiled implementations, or an exact solver restricted to smaller arms/horizons. No approximation may be relabelled as exact DP.

## Validation

- New combinatorial state-count function and tests added.
- Focused tests: **26 passed** across the new feasibility audit, retained small-DP probe, v6.66 execution preflight and v6.64 resource-accounting contract.
- The report is generated analytically from the retained v6.63 probe; no new benchmark data was collected.
- Full integrated suite NOT RUN / NOT VERIFIED.

## Not performed

No h=25 exact-DP execution, paper-scale BMPS, DQN 5M-step training, full matched-resource benchmark, confirmatory seed generation or confirmatory experiment. No gate promotion.

## Gate state

Unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.

## Artifacts

- `src/aether_v6/bmps_dp_horizon25_feasibility_v667.py`
- `tests/test_bmps_dp_horizon25_feasibility_v667.py`
- `results/dev/bmps_horizon25_exact_dp_feasibility_v667.json`
