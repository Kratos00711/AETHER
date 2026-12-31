# Arena-Deep v3 — G1/G3 development diagnostics

**Classification:** development-only diagnostics; not gate passes.

## G1 structural necessity
The four-stage delayed-reward chain requires depth-3 lookahead. B1 and depth-1/depth-2 expectimax return zero, while depth-3 expectimax and exact Bayes-adaptive DP return 1.48. This verifies that the environment can encode computation necessity, but the simulation planner has not yet been implemented on v3 and the depth-3 baseline solves this simple fixture. G1 remains unpassed.

## G3 oracle allocation headroom
For six chain agents, exact value curves over search depths 0–4 were used to select a depth allocation under 12 depth units. Equal split used `[2,2,2,2,2,2]`; the oracle selected `[0,1,2,3,1,2]`. On 500 held-out latent-world roots, mean reward per agent/root rose from 1.23830 to 1.61737; paired improvement +0.37907, paired root bootstrap 95% CI [+0.35327,+0.40547], positive roots 500/500.

This is a successful structural headroom demonstration for depth-unit allocation only. It does not pass G3 because the resource unit is not yet simulation count or end-to-end time, and the oracle uses exact value curves. The next step is to implement a simulation-budgeted allocator and evaluate its oracle upper bound and learned policy on independent development roots.

## Integrity
- No confirmatory seeds were generated or used.
- Existing P0–P11 and Track A reference files remain read-only.
- All v3 results are labelled development diagnostics.
