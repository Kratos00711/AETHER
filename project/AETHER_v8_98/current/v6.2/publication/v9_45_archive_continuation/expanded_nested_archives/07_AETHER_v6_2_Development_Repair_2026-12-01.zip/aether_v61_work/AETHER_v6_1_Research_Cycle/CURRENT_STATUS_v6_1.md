# AETHER current status — 1 December 2026

## What this package is

This is a repaired, separately versioned v6.1 development cycle. It is not the complete historical P0–P11 + Track A + Track B source repository.

## Repairs in this cycle

- VOC pilot prior/latent-value leakage corrected.
- Dynamic VOC nested Monte Carlo vectorized.
- True-world, planner and observation RNG streams domain-separated.
- BAMCP child-node registration repaired so later simulations can traverse a persistent deeper UCT tree.
- PROBE changed from a dominated single observation to a paid three-trial Beta-Binomial diagnostic batch; HARVEST remains one reward-bearing Bernoulli observation.
- Shared allocator deadline, finite-input, and non-positive marginal-benefit handling repaired.
- Meta-router finite-value and component-cap validation added.
- Deadline queue result retrieval made robust; H4 cold-start feasibility remains open.
- Cross-track research integration plan and updated related-work audit added.

## Current evidence

- Latest full test suite: **53 passed** (`PYTHONPATH=src python -m pytest -q`).
- Corrected 32-root G1 development pilot: BAMCP mean 3.8175; depth-2 expectimax 4.06875; paired difference -0.25125, bootstrap 95% interval [-0.931875, 0.445]. G1 not passed.
- Corrected 8-root high-budget G1 diagnostic (4,096 simulations): BAMCP-minus-depth-2 mean -1.0875. Development only.
- Corrected 8-root VOC pilot: Static VOC mean simple regret 0.00904; Dynamic VOC 0.04586; UCT 0.02510; random 0.07170. Debugging output only, not a method ranking.
- The old VOC pilot, old BAMCP pilots and old single-observation PROBE pilots are retained but superseded for inference under corrected semantics.
- No v6 confirmatory seeds have been generated or consumed.

## Gate status

| Gate | Status |
|---|---|
| G0 mathematical independent review | Human expert review outstanding |
| G1 computation necessity | Not passed |
| G2 estimator calibration | Incomplete |
| G3 allocation headroom | Not run |
| G4 canonical baseline fidelity/tuning parity | Incomplete |
| G5 end-to-end runtime/power | Incomplete; cold process startup issue |
| G6 preregistration/freeze | Not authorized |

## Historical evidence

P0–P11 and Track A v3 remain immutable. Track A's original P9 confirmatory primary hypotheses H1–H5 failed their registered gates. Track B v4/v5 results remain version-specific and are not pooled with v6.1. See `docs/Research_Program_Integration_Plan_v6.md`.

## Important access limitation

The current working archive includes v6 development source and the audit-chat export. The complete P0–P11/Track A/Track B dossier is available as indexed Library text, but the historical source ZIPs are not present as raw source archives in this working container. This package therefore does not claim to have merged or modified those historical source repositories. To complete the physical repository integration, supply the original full source ZIP containing P0–P11, Track A and Track B.
