# Baseline fidelity audit — Arena-Deep v3

Date: 30 November 2026. Status: incomplete; G4 not passed.

| Baseline | Current implementation | Fidelity status | Reason |
|---|---|---|---|
| B1 posterior-mean greedy | `arena_deep_v3.py` | Local semantics tested | One-step posterior-predictive immediate reward |
| Depth-d expectimax | `arena_deep_v3.py` | Local semantics tested | Exact posterior-predictive search to depth d with B1 tail |
| Posterior-sampled rollout | `posterior_sampling_v3.py` | New proposed method | Full-episode root posterior sampling; sampled-model greedy continuation; not MCTS/BAMCP |
| BMPS | absent | Excluded pending faithful implementation | No source-verified implementation or reference test |
| Dynamic VOC | absent | Excluded pending faithful implementation | No source-verified implementation or reference test |
| Canonical IDS | absent | Excluded pending faithful implementation | No source-verified implementation or reference test |
| Independent BAMCP | absent | Excluded pending faithful implementation | Must be separately implemented and tested; B8 cannot substitute |
| Equal allocator | diagnostic harness | Partial | Equal rollout-count split available; equal transition/time allocator benchmark incomplete |
| Oracle allocator | exact-value curve diagnostic | Upper-bound diagnostic only | Uses high-data/exact development value curves; not a deployable competitor |

Do not describe absent baselines as implemented. G4 remains open until all required feasible baselines have source-based fidelity checks and all methods receive equal tuning configurations, roots, and evaluation budget.
