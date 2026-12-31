# BAMCP Fidelity Audit — v6.1

**Date:** 1 December 2026  
**Status:** implementation repair completed; canonical fidelity still under independent review; G1 not passed.

## 1. Defect found

The original v6 `bamcp_action` sampled one posterior model per simulation and used UCT-like root statistics, but when a simulation reached a previously unseen child information state it performed a rollout without registering that child in the search tree. Because the child remained absent, later simulations reaching the same child again performed the same-depth rollout rather than traversing a persistent child node.

The implementation therefore did not build the intended multi-level Bayes-adaptive UCT tree. Its prior G1 results cannot be treated as faithful BAMCP evidence.

The same defect was present in the separate delayed-commitment BAMCP prototype.

## 2. Repair

When a simulation reaches a new nonterminal child state, the implementation now:
1. creates a node keyed by the sufficient Bayes-adaptive information state (posterior counts, investment mask, remaining horizon);
2. registers every legal child action with zero visits/value;
3. performs the rollout from that newly expanded state;
4. permits later simulations to traverse the registered node and deepen the tree.

One posterior model is still sampled at the root of each simulation and held fixed for that simulated trajectory. The true environment parameter is not passed to the planner.

The search functions expose diagnostics: expanded node count, maximum explicit tree depth, root visits and root action visit counts. Tests assert that search expands beyond the root.

## 3. Probe observation-model repair

The earlier Arena gave PROBE and HARVEST the same single Bernoulli observation, while HARVEST also paid a reward. PROBE was therefore dominated. v6.1 changes PROBE to a paid batch diagnostic with `probe_batch_size=3`; HARVEST remains a single Bernoulli outcome with reward.

The exact DP now uses the Beta-Binomial predictive distribution for batch probes. BAMCP simulations sample the batch conditional on the fixed root model. True-world evaluation uses a separate deterministic observation substream for every batch replicate. Tests check normalization, predictive mean, batch posterior updates and environment/planner agreement.

All prior Arena results using the single-observation PROBE semantics are historical and must not be pooled with v6.1.

## 4. Corrected G1 development result

Benchmark: Stateful Arena-Deep, H=8, K=4, Beta(2,2) priors, probe batch size 3, depth-2 expectimax, BAMCP 1,024 simulations, UCT exploration 1.4, 32 paired development roots 83001–83032.

| Method | Mean return |
|---|---:|
| B1 | 1.0125 |
| Depth-2 expectimax | 4.06875 |
| Corrected BAMCP | 3.8175 |

Paired BAMCP minus depth-2 expectimax:
- mean: **−0.25125**;
- percentile paired bootstrap 95% interval: **[−0.931875, 0.445]**;
- roots: 8 positive, 12 ties, 12 negative.

BAMCP minus B1:
- mean: **+2.805**;
- percentile paired bootstrap 95% interval: **[2.18375, 3.40625]**.

A separate 8-root high-budget diagnostic at 4,096 simulations and exploration 2.0 had mean BAMCP-minus-depth-2 difference **−1.0875**. This is a small diagnostic, not an inferential comparison.

**Interpretation:** corrected BAMCP improves substantially over B1, but has not demonstrated an advantage over depth-2 expectimax. G1 remains **not passed**. Do not claim a positive planner result.

## 5. Historical results invalidated for this implementation version

- Arena BAMCP pilots collected before child-node registration are retained but cannot support BAMCP fidelity or performance claims.
- Arena PROBE pilots collected under the one-observation model are retained but cannot support information-acquisition claims.
- Delayed-commitment chain pilots collected before batch-probe semantics are retained as superseded development output.
- All such roots remain development-only and are ineligible for confirmatory use.

## 6. Remaining work

- Compare the corrected implementation against the canonical BAMCP paper's algorithm and small reference examples.
- Verify UCT selection/backup details and model-sampling semantics independently.
- Tune simulations/exploration only on development roots, with the same tuning budget as expectimax and other baselines.
- Test on multiple delayed-information regimes, including cases where exact Bayes-adaptive DP is tractable.
- Keep G1 blocked until a predeclared, practically meaningful advantage over the strongest matched shallow planner is demonstrated on untouched confirmatory roots.


## 7. Static-Bayesian versus forgetting-filter semantics

The Arena supports a `learning_rate` parameter for discounted pseudo-count updates. When `learning_rate < 1`, the update is not the exact posterior for a static persistent Beta-Bernoulli parameter. Exact Bayes-adaptive DP and canonical static-parameter BAMCP now reject such configurations. The forgetting variant must be treated as a separate approximate/nonstationary filter and compared against an explicitly specified nonstationary generative model; it cannot be mixed into the static-parameter Bayesian calibration ladder.
