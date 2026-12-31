# AETHER — Track A companion deliverables (v3)

**Status:** v3 internal revision; bibliography and focused related-work review updated; independent human review and author declarations remain outstanding.  
**Date:** 30 November 2026.  
**Authorization:** Track A approved by the user; R1 selected as a separately labelled exploratory B1 diagnostic using independent synthetic states.

## Contents

- `paper/TrackA_Manuscript_Draft_v3.md` — current revised Track A manuscript.
- `paper/TrackA_Manuscript_Draft_v2.md` — preserved prior v2 manuscript.
- `paper/references_trackA.bib` — corrected/expanded bibliography for citations [1]–[22].
- `archive/original_trackA_v1/` — untouched original supplementary Track A v1 files and original user-supplied manuscript text.
- `analysis/trackA_exploratory_analysis.py` — reproducible exploratory analysis script.
- `results/trackA_results.json` — machine-readable results and analysis scope metadata.
- `results/table1_budget_buys.csv` — R1/R2 synthetic-state B1 diagnostic.
- `results/table2_h5_components.csv` — post-hoc H5 component and partial-rank associations.
- `results/table3_evpi_scaling.csv` — Arena-N EVPI scaling results.
- `figures/fig1_budget_buys.png` — rollout budget versus exact posterior-mean greedy baseline.
- `figures/fig2_h5_predictors.png` — post-hoc H5 predictor scatter plots.
- `figures/fig3_evpi_scaling.png` — Arena-N EVPI estimator scaling against randomized-QMC reference.
- `docs/reference_verification.tsv` — reference verification statuses and source records.
- `docs/trackA_claim_chart.md` — claim-to-evidence boundaries.
- `docs/trackA_revision_log.md` — work performed and integrity constraints.
- `docs/trackA_publication_readiness.md` — remaining human and publication tasks.
- `docs/p9_integrity_manifest.json` — hash comparison against the original release ZIP for all P9 confirmatory outputs, seed ledger, preregistration and freeze file.
- `docs/analysis_run_manifest.json` — script/runtime/input manifest.
- `docs/source_input_manifest.md` and `docs/manuscript_v1_to_v2.diff` — input provenance and original v1-to-v2 diff.
- `docs/related_work_comparison_v3.md` — focused comparison of the six closest works.
- `docs/technical_adversarial_review_v3.md` — AI-assisted adversarial technical review (not human peer review).
- `docs/TrackA_v3_SHA256SUMS.txt` — checksums for v3 package contents.

## Critical interpretation boundaries

1. **P9 was not rerun.** No P9 test seed was replayed, regenerated or consumed. The original release ZIP and its P9 artifacts remain unchanged.
2. **R1 is not a P9 re-analysis.** The preserved E2/E3/E5 summaries lack decision-level posterior states and exact-Q vectors. The percentage of original P9 gaps removed by B1 is not estimable from the archive. The B1 result here uses fresh independent synthetic posterior states and is exploratory/post-hoc.
3. **Exact greedy means zero Monte Carlo rollouts, not zero CPU time.** No equal-wall-clock result is claimed.
4. **H5 remains failed.** The registered positive-direction gate and original confirmatory result are unchanged. All reverse-sign/component analyses are post-hoc.
5. **R6 is Arena-N only.** It uses a randomized Sobol numerical quadrature reference, not a symbolic closed-form oracle. It does not change or pass T1/E1 H1.
6. **References are not all fully verified.** [2], [15] and [20] retain explicit partial/unverified flags. Independent human expert review is still required.

## Reproduction

From the AETHER project root (the source release used for this run was package 1.8.0):

```bash
REPO=/path/to/AETHER_Research \
OUT=/path/to/TrackA_v2/results \
FIG=/path/to/TrackA_v2/figures \
python /path/to/TrackA_v2/analysis/trackA_exploratory_analysis.py
```

Dependencies: Python 3.13-compatible NumPy, SciPy, pandas and Matplotlib. Exact package versions for this execution are recorded in `docs/analysis_run_manifest.json`.

The script reads the AETHER Arena-N payoff/model/planner modules and `results/phase10/H5_HELDOUT_PHASE_DIAGRAM.csv`. It generates fresh synthetic RNG streams whose seeds are recorded in `results/trackA_results.json`. It does not read the P9 seed values or execute P9 experiment runners.
