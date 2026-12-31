# AETHER v6.25 — current continuation state

Active development remains on the v6 line; the active package directory remains `current/v6.2/` for historical continuity.

## v6.25 changes

1. Added `src/aether_v6/stochastic_pst.py` with a finite stochastic partial-search-tree representation, transition-weighted static `phi_n` recursion, correlated Gaussian leaf posterior, and one-computation Definition 3 `VOC(phi)` estimation. Candidate comparisons use common random numbers; Monte Carlo standard errors are reported; finite-MC negative estimates are not clipped.
2. Added a height-4 binary PST builder matching the paper's reported bandit-tree PST height and 32 frontier state-actions.
3. Added `StochasticBanditTree.leaf_state_action_values(pst_height)` to compute exact ground-truth Q* values for PST frontier state-actions, including remaining stochastic transitions.
4. Cross-validated the height-4 PST static root values against the full environment's exact bottom-up root Q-values (absolute tolerance 1e-12).
5. Corrected Appendix D observation-noise interpretation. Paper notation and supplement support treating N(0,0.1) and N(0,0.01) as variances. v6.24 had treated them as SDs. New config fields are variance-named; `observation_noise_sd` is derived as sqrt(variance). Historical v6.24 diagnostic JSON is preserved and explicitly not evidence for corrected noise settings.

## Validation

- Targeted combined suite: 41 passed (after final selector regression was added; see run record).
- Python compilation: passed.
- Complete integrated suite: attempted, exceeded 300-second limit at approximately 57% progress; NOT VERIFIED.
- No paper-scale policy experiment, hyperparameter tuning, or confirmatory run performed.

## Source-faithfulness boundary

This is a stochastic-transition static PST/VOC(phi) reference, not complete Sezener–Dayan Algorithm 1. The UCT per-successor tree map, tree expansion and rollout-return generation are not yet connected. The paper omits VOC(psi) from its stochastic bandit-tree experiment due to computational expense; no VOC(psi) bandit-tree result is claimed.

## Gate status

G0 open; G1 not passed; G2 open; G3 open; G4 open/not passed; G5 open; G6 not frozen. No confirmatory seed manifest exists. Historical P0–P11, Track A, Track B, and v6.24 evidence remain preserved.

## Next task

Connect each PST frontier state-action computation to a persistent UCT tree rooted at the corresponding successor state. Implement Algorithm 1's per-leaf UCT map, expansion and rollout sample; update the Gaussian leaf posterior with those rollout returns. Validate the sample mean/variance and convergence to independently computed Q* on small trees before any paper benchmark grid or tuning.
