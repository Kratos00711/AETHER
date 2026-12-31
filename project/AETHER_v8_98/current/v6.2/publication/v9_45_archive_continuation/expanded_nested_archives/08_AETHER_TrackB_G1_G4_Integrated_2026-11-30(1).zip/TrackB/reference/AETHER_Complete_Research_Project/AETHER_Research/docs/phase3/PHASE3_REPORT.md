> **Status correction (28 Nov 2026):** This is the earlier T1 multi-step fixed-continuation estimator validation. It is retained as supporting estimator work and is **not** the official master-plan P3. Official P3 is Arena-N; see `PHASE3_ARENA_SPEC.md` and `PHASE3_ARENA_REPORT.md`.

# AETHER — Phase 3 completion report

Phase 3 extends Phase 2 to multi-step T1 rollouts under a frozen, explicitly specified continuation policy: posterior-predictive greedy after a forced root action. For each sampled stationary opponent model, the implementation computes conditional root action values exactly by recursively enumerating opponent-response branches. It also reports per-model oracle-action disagreement as a separate diagnostic (not as root regret), and simulates paired multi-step trajectories with common random numbers and retains covariance among action estimates.

The key methodological separation is that conditional rollout regret is evaluated against exact Q averaged over the same finite posterior-model sample. This isolates trajectory Monte Carlo selection error from posterior integration error. The latter remains finite-sample Monte Carlo and is not described as exact.

The validation grid covers horizons 2 and 3 and 16, 64, and 256 rollout replicates per posterior model/action. A prior of Dirichlet(1.2, 1.0, 0.9) avoids the symmetric root tie for the cyclic payoff. Reproduce with `python scripts/run_phase3_validation.py`.

**Scope boundary:** this is not the Bayes-optimal continuation policy and does not report full-episode regret against the Phase 1 DP oracle. It does not implement THINK/PROBE/ACT, PROBE likelihoods, CRR control, multi-agent allocation, Arena-N, Unity, or establish novelty/performance superiority. Phase 3 validates the multi-step fixed-policy estimator plumbing and its finite-rollout behavior only.
