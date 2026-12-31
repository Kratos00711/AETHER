# AETHER v6.26 — current continuation state

Active development remains on v6; the active package directory remains `current/v6.2/` for continuity. v6.26 is the latest development increment.

## Changes

1. Added `PersistentUCT` to `src/aether_v6/uct_mcts.py`. It preserves the UCT tree across calls and returns one complete cumulative rollout return per additional simulation.
2. Fixed a new sampler regression found during integration: when a path traversed an already-expanded terminal child, the sampler initially returned only terminal value zero instead of the accumulated root-to-terminal reward. The returned sample is now the fully backed-up root return; a regression test protects this.
3. Added `src/aether_v6/uct_rollout_sampler.py`. Each PST leaf state-action samples its stochastic first transition and queries a persistent UCT tree rooted at the successor state. Different successor states retain separate trees.
4. Added explicit Gaussian posterior update from a rollout return via `update_gaussian_leaf_posterior`; caller must supply likelihood noise variance.
5. Added calibration script and raw output: `experiments/voc_uct_rollout_calibration_v626.py`, `results/dev/uct_rollout_calibration_v6_26.json`.
6. Calibration on one depth-3 development instance: exact Q*=0.465171; pooled mean of eight 2,000-sample replicates=0.458970; mean absolute replicate bias=0.006300; max absolute replicate bias=0.010166; between-replicate SE=0.001145.
7. Mean rollout sample variance=0.057365, versus terminal arm observation-noise variance=0.0025. This shows that rollout variance includes transition and adaptive-policy variability; do not set Gaussian likelihood variance equal to terminal arm noise automatically.

## Validation

- Targeted UCT-rollout, UCT, stochastic-PST, Gaussian-posterior and PST tests: **33 passed in 10.54s**.
- Python compilation: passed.
- Full integrated suite: NOT RUN TO COMPLETION / NOT VERIFIED in this increment.
- No paper-scale 128-arm experiment or tuning was run.

## Source-faithfulness boundary

The implementation follows the paper's stated use of UCT as a base-policy subroutine to draw rollout samples from PST leaf nodes. UCT is adaptive and the paper acknowledges its samples are non-stationary, while treating them as IID in the Gaussian observation model. AETHER records this caveat. The Gaussian likelihood variance remains an explicit tuned/calibrated input; rollout variance is not assumed equal to terminal arm noise.

This does not establish complete author-code equivalence or paper-scale replication. G4 remains OPEN / NOT PASSED.

## Gate status

G0 open; G1 not passed; G2 open; G3 open; G4 open/not passed; G5 open; G6 not frozen. No confirmatory seed manifest exists.

## Next task

Validate the rollout sampler across multiple small tree depths and both correlated/uncorrelated reward models; quantify non-stationarity and likelihood misspecification; test posterior calibration and VOC(phi) selection after real rollout observations; then perform the paper's 128-arm budget ladder only after calibration and tuning parity are specified.
