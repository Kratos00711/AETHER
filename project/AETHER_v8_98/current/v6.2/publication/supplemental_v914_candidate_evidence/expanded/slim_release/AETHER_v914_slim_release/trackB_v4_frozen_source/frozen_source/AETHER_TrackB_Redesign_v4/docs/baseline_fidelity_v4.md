# G4 baseline fidelity and tuning audit — v4

## Included methods

| Method | Operational definition in v4 | Correctness evidence |
|---|---|---|
| B1 one-step metareasoning | One-query lookahead with stop action; terminal parity remains uncertain until the gated diagnostic chain is complete | Exact depth-1 Bellman equality to 0.5; `tests/test_model.py` |
| Depth-d expectimax | Exact posterior-predictive expansion over d query actions, with stop available at every state | Exact depth-1/2 values 0.5 and depth-3 value 0.7402; `tests/test_model.py` |
| Fixed prior allocator | Ranks projects by known stake × prior expected value; does not use screening outcomes | `tests/test_allocator.py` and `allocator.py` |
| Equal split | Screens all four projects, distributes six diagnostic units round-robin, completes projects 0 and 1 | Budget-conservation test: 4 screen + 6 diagnostic units = 10 |
| Posterior-conditioned dynamic allocator | Screens all projects, computes posterior expected marginal gain per two diagnostics, completes the three highest scores | Public-observation-only implementation and endpoint tests in `tests/test_allocator.py` |
| Oracle allocator | Uses latent project quality to select projects; reference upper bound only | Clearly isolated in `oracle_completed`; never included as a deployable method |

## Explicit exclusions

BMPS, dynamic VOC, canonical IDS and independent BAMCP remain excluded from the v4 comparator set under the prior formal scope amendment. The v4 study does not claim to reproduce them and does not call any proxy by those names.

## Tuning procedure

The same 16 development roots were used to select depth d from {1,2,3} and signal-weight w from {0,0.5,1}. The same normalized terminal-accuracy metric was used for both. The 16 held-out roots are disjoint and were read only after selection. The declared 120-second per-method cap was not approached. G4 is a source-fidelity and tuning-parity gate; it is not a superiority gate.
