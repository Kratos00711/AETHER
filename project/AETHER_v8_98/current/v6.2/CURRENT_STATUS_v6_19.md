# AETHER v6.19 — current status

- Audited the VOC pilot's `uct` comparator identity against Sezener & Dayan (2020), Section 5 and Supplement Algorithm 1.
- Found the implementation is a custom two-level heuristic (UCB over root groups, then posterior-mean/UCB over leaves), not canonical UCT/MCTS with persistent child-state trees and rollout closure.
- Renamed the new pilot method label to `hierarchical_ucb`; added a deprecated `run_uct` compatibility alias with a warning. Historical pilot outputs are preserved and not silently rewritten.
- Updated the baseline fidelity register and VOC audit to exclude this heuristic from canonical UCT claims.
- This is a fidelity/naming repair, not a performance improvement. No canonical UCT implementation has been added.
- Targeted VOC and baseline-identity tests: pending execution. Full suite status remains NOT VERIFIED until the full run completes.
- G0 awaiting independent review; G1 not passed; G2–G5 open/incomplete; G6 not frozen. No confirmatory seeds generated.
