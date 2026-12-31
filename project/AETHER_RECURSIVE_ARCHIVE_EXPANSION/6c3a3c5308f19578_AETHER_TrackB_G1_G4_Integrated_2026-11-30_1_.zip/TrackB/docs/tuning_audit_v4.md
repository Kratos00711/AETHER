# Tuning-effort audit — G4 v2

**Date:** 30 November 2026  
**Result:** parity protocol passed for the restricted implemented core set; full G4 remains open because named literature methods are excluded.

## Locked design

- Same 16 fresh development roots for tuning and same 16 separate roots for held-out evaluation.
- Same exact conditional expected policy-value metric, normalized by payoff-range × horizon.
- Same 120-second per-method tuning wall-clock cap.
- Three candidate configurations for each tunable method: posterior rollout M={8,16,32}; expectimax depth={1,2,3}.
- B1 has no hyperparameters and is retained as one fixed configuration; equal split likewise has no tuning parameter. Oracle allocation is a privileged diagnostic, not a competitor.
- Selection used tuning roots only. Held-out roots did not influence selection.

## Observed tuning effort and selection

| Method | Candidate count | Tuning wall time | Selected config | Mean normalized return on tuning roots |
|---|---:|---:|---:|---:|
| B1 | 1 fixed | 0.0044 s | fixed | 0.438196 |
| Expectimax | 3 | 0.3641 s | depth 3 | 0.441148 |
| Posterior rollout | 3 | 0.3687 s | M=32 | 0.432083 |

All methods remained below the 120-second cap. The fixed B1 baseline has no tuning freedom; its one configuration is not artificially expanded to three duplicate configurations.

## Held-out development evaluation

| Method | Selected config | Mean normalized return |
|---|---:|---:|
| B1 | fixed | 0.404130 |
| Expectimax | depth 3 | 0.409257 |
| Posterior rollout | M=32 | 0.398484 |

This held-out evaluation is an audit of the selection protocol, not a superiority claim or a confirmatory result. It is consistent with the earlier G1 finding that the posterior rollout method did not establish an advantage over expectimax.

## Missing comparators

BMPS, dynamic VOC, canonical IDS, and an independent BAMCP are excluded because source-faithful implementations and correctness checks are not available. See `docs/baseline_fidelity_v4.md`. The v4 audit therefore demonstrates equal tuning opportunity only for the restricted core set. Full G4 cannot pass until the missing comparators are implemented faithfully or formally removed from the study scope through a documented plan revision.
