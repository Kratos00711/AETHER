# Runtime benchmark — v3 preliminary

Date: 30 November 2026. Status: G5 not passed.

Branching graph: 8 projects, 3 contexts, horizon 5. Evaluation: 120 latent-world roots × 2 episodes.

- Posterior-sampled rollout, 30 rollouts/decision: 108,000 simulated transitions; policy evaluation wall time 0.964s; aggregate measured planner time 0.946s.
- Depth-2 expectimax: 107,040 transition-proxy operations; measured decision computation time 0.008s.
- These are algorithm-specific development timings in this runtime, not a full system benchmark. The planner's Python rollout implementation is materially slower than expectimax despite similar transition counts.

Missing for G5: shared allocator overhead, environment and logging integration, checkpoint/restart, complete confirmatory job projection, external benchmark run, and available compute ceiling.
