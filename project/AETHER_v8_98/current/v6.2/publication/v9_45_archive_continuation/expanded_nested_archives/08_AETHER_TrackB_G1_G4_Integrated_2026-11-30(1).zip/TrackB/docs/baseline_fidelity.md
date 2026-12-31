# Baseline fidelity register — Track B

**Status: incomplete; G4 not passed.** A method is included as a named literature baseline only after source-based implementation and correctness verification. No proxy is relabelled as the original method.

| Method | Current implementation/status | Fidelity decision | Evidence / next requirement |
|---|---|---|---|
| B1 exact posterior-mean greedy | `b1_action` in `src/triage_b/arena_deep_stateful.py` | Included for internal testbed; correctness checks exist | Verify exact one-step action-value behavior in tests |
| Depth-d expectimax | `depth_d_expectimax_action` | Included; depth-1/2 used in G1 tuning | Small-instance cross-check and shared tuning audit required |
| Fixed-budget planner | MCTS at fixed simulation counts exists | Candidate only | Need complete matched evaluation against stopping rule |
| Equal-split allocator | Reference allocation in G3 pilot | Diagnostic only | Needs full episode, equal-simulation and equal-time comparator |
| Oracle allocator | Exact marginal-value diagnostic in G3 pilot | Upper-bound diagnostic only; never a competitor | Pilot limited to root-action regret curves |
| Root-sampled posterior MCTS | `root_sampled_mcts_action` | Proposed method candidate | G1 v1 fails versus expectimax; not a validated primary method |
| BMPS (Callaway et al., 2018) | Not implemented | Excluded | No source-faithful implementation or correctness test in this workspace |
| Dynamic VOC (Sezener & Dayan, 2020) | Not implemented | Excluded | No source-faithful implementation or correctness test in this workspace |
| Canonical IDS (Russo & Van Roy) | Not implemented | Excluded | No source-faithful implementation or correctness test in this workspace |
| Independent BAMCP | Not implemented | Excluded | Must be independently implemented and tested; existing B8/MCTS code is not a substitute |
| Existing B8 | Track A artifact only | Continuity reference, not canonical BAMCP | Must retain its approximate BAMCP-style label |

## G4 ruling
G4 **fails / remains open**. The required literature baselines have not been faithfully implemented, and the proposed method, expectimax, and B1 have not yet received a complete common tuning-budget audit for the allocation/stopping experiments. The safe choice is to exclude BMPS, dynamic VOC, canonical IDS, and independent BAMCP from any claim until they are built faithfully. The paper must disclose those exclusions. This is not a pass by omission.
