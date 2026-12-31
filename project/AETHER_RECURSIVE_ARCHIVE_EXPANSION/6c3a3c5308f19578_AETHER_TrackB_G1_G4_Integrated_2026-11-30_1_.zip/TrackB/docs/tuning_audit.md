# Tuning-effort audit — current status

G4 requires equal configuration counts, development roots, compute allowance, and primary metric for every included tunable baseline.

| Method | Tuning candidates / budget documented | Same roots and metric verified | Correctness/fidelity status | Eligible for confirmatory comparison? |
|---|---|---|---|---|
| B1 | No tunable parameters | Not applicable; evaluation budget parity still required | Internal tests | No; G1 is failed and global parity incomplete |
| Expectimax | Depth {1,2} in G1 v5 | G1-specific matched tuning; not yet parity-audited for G2/G3 methods | Internal implementation; small-state tests | No |
| Posterior-sampled rollout | M {16,32} in G1 v5 | G1-specific | Internal tests | No |
| Root-sampled MCTS | M {64,128,256}, c=1.4 in G1 MCTS v1 | Candidate search budget not fully matched to expectimax | Internal tests | No |
| Equal split | One deterministic rule | Same total simulations in G3 pilot | Correct by construction | Diagnostic only |
| Oracle allocator | Exact marginal-value curve | Same total simulations in G3 pilot | Upper bound; limited pilot estimand | Diagnostic only |
| BMPS / dynamic VOC / IDS / independent BAMCP | Not run | No | Not implemented faithfully | Excluded |

**Conclusion:** no complete parity claim is justified. G4 is not passed.
