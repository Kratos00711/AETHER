# AETHER v6.67 — Current Status

**Increment:** BMPS horizon-25 exact-DP feasibility audit.  
**Date:** 3 December 2026.  
**Base:** complete v6.66 integrated workspace.

## Deliverables
- Exact count-state cardinality derivation `C(n + 2k, 2k)` for k arms and at most n Bernoulli computation outcomes.
- Non-executing h=25 feasibility report using retained v6.63 k=5,h=8 probe as a clearly labelled linear-extrapolation anchor.
- Tests for all k=2..5 exact state counts and report limitations.
- Technical audit and machine-readable development result.

## Findings
- At 24 computations: k=2 20,475; k=3 593,775; k=4 10,518,300; k=5 131,128,140 exact count states.
- A single-point linear extrapolation from k=5,h=8 suggests ~24.08 GB Python-traced allocation and ~1,595.6 s for k=5,h=25. These are not measured requirements or guarantees; tracemalloc is not peak RSS.
- Current recursive Python lru_cache exact DP should not be scheduled for k=5,h=25 without a separate resource budget or re-engineered solver. Exact DP is not mathematically impossible; current implementation feasibility is unproven.

## Validation
Focused tests: **26 passed** across new feasibility, retained DP probe, execution preflight and resource-accounting suites. Full integrated suite NOT RUN / NOT VERIFIED.

## Not performed
No h=25 exact DP execution, paper-scale BMPS, DQN 5M-step training, matched-resource benchmark, confirmatory seeds or confirmatory experiments. No gate promotion.

## Gate state — unchanged
G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.
