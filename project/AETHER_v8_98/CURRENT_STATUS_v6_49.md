# AETHER v6.49 — Non-oracle realized-return external-outcome diagnostic

**Date:** 3 December 2026  
**Classification:** development-only construct-validity audit; not independent replication; not confirmatory.

## Main question

Does leave-one-run-out peer policy disagreement add held-out predictive information about independently evaluated realized reward, beyond tree-node count, sampling wall-clock time, and visited-state coverage?

## Design and provenance

- Reused the verified v6.44 latent worlds and frozen UCT policy maps; no UCT searches were rerun.
- 96 worlds per depth × reward-model stratum; 8 search replicates per world/coefficient.
- Depths 3/4; correlated Gaussian and uncorrelated Uniform reward models.
- Frozen exploration grid `{0.5, sqrt(2), 2.0}`.
- 36,864 candidate policy maps; 9,216 run-level records; 12 conditions.
- Each candidate policy evaluated on 512 independent evaluation episodes; 18,874,368 total policy-evaluation episodes.
- 1,536 domain-separated evaluation RNG streams; zero overlap with the v6.44 search-seed ledger.
- Outcome: mean sampled terminal reward across the four candidate state-action leaves for each run. No oracle action mismatch, exact regret, or Bellman-gap label is used as the predictive outcome.
- Five-fold grouped-by-world cross-validation; all eight run records from a world remain in one fold.
- Baseline OLS: tree nodes + search wall time + visited-state coverage. Extended OLS adds peer disagreement.

## Main result

Equal-weighted macro-average relative held-out RMSE reduction across the 12 fixed conditions:

**1.12%**  
Exploratory paired stratified world-cluster bootstrap 95% interval: **[0.32%, 1.95%]**, conditional on the fitted cross-validation models.

- Point RMSE improvement in 9/12 cells; worsening in 3/12.
- Cell-level intervals are mixed; this is not a universal condition-level benefit.
- The result is modest and heterogeneous, and the macro aggregate was not preregistered.

## Important limitations

1. Reuses v6.44 latent worlds and policies; fresh evaluation RNG does not constitute independent world replication.
2. The four candidate leaves are equally averaged; this may not represent a single deployed root decision.
3. Disagreement requires eight search replicas; the full cost of obtaining peer runs is not charged.
4. At 512 evaluation episodes, Monte Carlo SE remains about 19.5–27.6% of run-outcome SD in Uniform cells.
5. Bootstrap intervals resample held-out worlds but do not refit fold models; they are conditional on fitted CV models.
6. Twelve cell-level intervals are exploratory and unadjusted.
7. The simulator uses latent worlds to generate reward samples; this is not a real deployment study.
8. Predictive lift does not establish causal or intervention benefit.

## Validation

- v6.44 checkpoint hashes: 1,152/1,152 verified.
- Evaluation/search seed overlap: 0.
- New v6.49 + v6.48 targeted tests: 11 passed.
- Relevant UCT regression group: 38 passed.
- `compileall src tests experiments`: passed.
- v6.49 package manifest: 1,475/1,475 verified; workspace manifest: 3,379/3,379 verified; zero mismatches.
- Full integrated package suite: **NOT VERIFIED** (execution interrupted before completion).

## Gate status

No gate promoted. G0 independent review outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen. No confirmatory seed manifest or confirmatory run was created.

## Next

Obtain independent statistical review; resolve outcome aggregation, evaluation precision, peer-run cost, and model-refitting uncertainty; then draft a fresh-world protocol with separate development and locked test worlds. No confirmatory seeds before applicable master-plan gates pass.

See `docs/UCT_Realized_Return_External_Outcome_Audit_v6_49.md` for full methods, results, qualifications, and reproduction.
