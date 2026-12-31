# AETHER v9.20 — BMPS paired development runner integration

**Base:** v9.19 complete-history workspace  
**Active branch:** `current/v6.2`  
**Classification:** paired development infrastructure + smoke test  
**Confirmatory status:** NO-GO / NOT RUN

## Implementation

Added `bmps_paired_candidate_runner_v920.py`. It runs the existing BMPS multi-option policy and the v9.19 candidate adapter on the same latent Beta(1,1) world and the same pre-generated per-arm potential Bernoulli outcome streams.

Each policy receives only its public posterior parameters, costs, horizon, and its own decision-estimation randomness. Latent arm means are held by the evaluator and used only for terminal scoring. Outcome streams are indexed by arm and pull number, so differing action order does not change the potential outcome available for a given arm/pull index.

BMPS source was not modified. The runner is deliberately separate from the existing BMPS paper-scale protocol and is not presented as its confirmatory integration.

## Smoke result

One deterministic development invocation (seed 920; 2 arms; horizon 5; cost 0.01; 256 feature samples) completed:

- BMPS: 4 computations, net reward 0.5482683.
- AETHER candidate: 2 computations, net reward 0.5682683.
- Both used the same latent world and per-arm potential outcome streams.

**This single smoke episode is not a performance estimate.** It must not be cited as evidence that AETHER is better. It is included only to show the paired runner executes and preserves shared-world coupling.

## Tests

Executed BMPS-focused regression tests plus new adapter and runner tests:

`120 passed, 1 warning in 6.70s`

The warning is the existing scikit-learn Gaussian-process `WhiteKernel` noise-level convergence warning in the BMPS protocol partition test. No test failures.

New runner tests cover deterministic reproducibility, shared world/potential outcomes, legal computation counts, and seed differentiation.

## Semantic limitations and next gates

The v9.19 adapter remains a one-step expected EVPI-reduction candidate. It does not explicitly estimate the finite-computation regret component `R_comp`, nor does it perform multi-step value-of-computation planning. The BMPS candidate runner demonstrates common-world coupling but does not resolve that scientific mapping.

Before any confirmatory AETHER-vs-BMPS experiment:
1. Independent domain review must approve or reject the adapter's mapping to AETHER's registered THINK–PROBE–ACT / EVPI / `R_comp` framework.
2. Specify whether and how finite computation regret is represented in this task; if not representable, constrain claims and rename the tested policy accurately.
3. Freeze shared-stream semantics, action horizon, candidate Monte Carlo precision, decision-stability checks, BMPS tuning/shortlist ambiguity, primary outcome, paired analysis, and resource caps.
4. Integrate the paired runner into the phase-aware resource recorder and verify measured end-to-end accounting.
5. Obtain explicit authorization before generating confirmatory seeds.

No confirmatory seeds were generated, no benchmark-scale run was performed, and no superiority claim is supported by v9.20.
