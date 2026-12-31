# AETHER v6.74 — Native Instrumentation and Adversarial Parity Tests

**Date:** 2026-12-03  
**Base:** v6.73 audit  
**Classification:** instrumentation-contract implementation and synthetic tests

## Implemented

- Generic adapter records now leave unmeasured count fields as `None`, rather than manufacturing zero values.
- Explicit measured zeros remain recorded (e.g. KG/greedy posterior Monte Carlo draws).
- Added method-specific native work units for greedy, Thompson, IDS, V-IDS, KG, BMPS decisions/episodes/tuning/protocol calls, exact DP, and DQN training/evaluation variants.
- Added identity-to-unit validation in `ResourceRecord`; adapter identities cannot silently switch units.
- Preserved the v6.72 VOC/BAMCP/UCT identities and their separate native counters.
- No common scalar was introduced. Heterogeneous native units remain ineligible for equal-simulation/joint-cap comparison; use an appropriately specified equal-wallclock panel for cross-family comparison.

## Important interpretation

The native counters describe implementation-level work units. They do not establish that algorithms are equally faithful to their canonical papers, that one unit has equal cost across methods, or that a comparison is scientifically fair. IDS/V-IDS posterior draws, KG exact arm evaluations, DP memoized states, BMPS posterior-arm draws, DQN environment steps, VOC leaf computations, and search simulations remain distinct.

## Evidence limits

Validation: 44 targeted tests passed across the baseline instrumentation, resource accounting, resource sampling/workload, BMPS tuning, and isolated-resource test modules. Validation is limited to targeted synthetic instrumentation and contract tests. Full integrated suite, benchmark-scale runs, canonical author-code reproduction, and independent human review remain unverified/outstanding. No new seeds, confirmatory experiments, or gate promotions were performed.
