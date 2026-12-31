# AETHER v6.26 — Persistent UCT rollout sampler integration

## Scope

This increment connects the stochastic bandit-tree PST frontier state-actions to persistent UCT search trees rooted at sampled successor states. It follows the methodological description in Sezener & Dayan (2020), Section 5: UCT is called as a base-policy subroutine to draw samples from leaf nodes; because UCT is adaptive, the resulting samples are non-stationary in practice even though the paper treats them as IID for its Gaussian observation model.

This is an executable integration step, not a claim that the entire paper's Algorithm 1, author implementation, or full benchmark has been reproduced.

## Implementation

### `PersistentUCT`

`src/aether_v6/uct_mcts.py` now includes a stateful UCT object that:

- Retains the search tree across calls.
- Keys nodes by `(state, remaining_horizon)`.
- Performs one UCB-guided simulation per `sample_return` call.
- Expands unseen child states and closes the simulation with a uniformly random rollout.
- Backs up cumulative discounted returns.
- Returns the complete root-to-terminal sampled return, including rewards on already-expanded paths.

A regression check was added for the repeated-path case. During development it exposed a defect in the new sampler: it returned only the terminal value when traversing an already-expanded child, rather than the accumulated path return. The sampler now returns the fully backed-up root return. The older `run_uct` result estimates already used backed-up cumulative returns; this defect was specific to the new one-simulation sample API.

### `UCTLeafRolloutSampler`

`src/aether_v6/uct_rollout_sampler.py`:

1. Receives a PST frontier state-action `(prefix, LEFT/RIGHT)`.
2. Samples its first stochastic transition under the benchmark's 0.75/0.25 transition model.
3. Retrieves or creates a persistent UCT tree for the sampled successor state and remaining horizon.
4. Runs one additional UCT simulation and returns its cumulative rollout return. If the sampled successor is terminal, it returns the noisy terminal arm observation directly.
5. Maintains separate persistent trees for distinct successor states.

The sampler reports rollout calibration against exact `Q*` values available from the finite bandit-tree environment.

### Gaussian posterior update

`update_gaussian_leaf_posterior` maps a rollout return to its PST leaf dimension and applies the existing conjugate multivariate Gaussian update. The likelihood variance is an explicit caller-supplied parameter. It is not automatically equated to the environment's terminal arm observation-noise variance.

## Calibration experiment

Development experiment: `experiments/voc_uct_rollout_calibration_v626.py`.

- Environment: depth 3, uncorrelated Uniform[0,1] arm means, terminal observation-noise variance 0.0025.
- Environment seed: 22.
- Candidate leaf: `("0", "RIGHT")`.
- Exact `Q*`: 0.4651710271.
- Eight independent UCT sampler seeds; 2,000 rollout samples per seed; UCT exploration coefficient 0.5.

Observed summary:

| Metric | Result |
|---|---:|
| Pooled mean of replicate means | 0.4589701914 |
| Mean absolute replicate bias | 0.0062997109 |
| Maximum absolute replicate bias | 0.0101663885 |
| Mean rollout sample variance | 0.0573648426 |
| Terminal observation-noise variance | 0.0025 |

Raw per-replicate results are in `results/dev/uct_rollout_calibration_v6_26.json`.

### Interpretation and limitations

- The mean calibration is encouraging on this small depth-3 test, but it does not establish convergence for the depth-7/128-arm benchmark.
- UCT's rollout samples are adaptive and non-stationary because its persistent tree changes its selection policy. They are not IID by construction.
- The empirical rollout variance includes transition uncertainty and changing UCT policy effects, in addition to terminal arm observation noise. In this diagnostic it is about 22.9 times the terminal observation-noise variance. Therefore the terminal noise variance must not be passed blindly as the Gaussian likelihood variance for rollout returns.
- The paper describes known Normal noise parameters for computation returns and notes the adaptive/non-stationary sampling caveat. AETHER must calibrate/tune the likelihood noise for rollout returns separately and report sensitivity; no automatic plug-in variance is claimed here.
- The Gaussian posterior update is a modelling approximation unless the rollout-return likelihood assumptions are validated for the target setting.
- No paper-scale tuning, 128-arm policy experiment, confirmatory seed generation, or G4 closure occurred.

## Validation

Targeted regression command:

```bash
PYTHONPATH=src python -m pytest -q \
  tests/test_uct_rollout_sampler_v626.py \
  tests/test_uct_mcts_v620.py \
  tests/test_stochastic_pst_v625.py \
  tests/test_gaussian_posterior_v621.py \
  tests/test_partial_search_graph_v623.py
```

Result: **33 passed in 10.54 seconds**. `python -m compileall -q src tests` passed.

The full integrated test suite was not run to completion in this increment and remains **NOT VERIFIED**.

## Gate impact

- G4: partial implementation evidence added; remains OPEN / NOT PASSED.
- G0: independent mathematical review remains outstanding.
- G1: remains NOT PASSED.
- G2, G3, G5: remain OPEN.
- G6: not frozen. No confirmatory seeds generated.

Historical P0–P11, Track A, Track B, v6.24 and v6.25 evidence remains preserved. v6.24 noise-misinterpreted diagnostics remain historical and are not promoted to corrected benchmark evidence.
