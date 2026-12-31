# AETHER Track A — revision log

**Revision:** Track A v2, 30 November 2026  
**Input:** independent review plan v2, Track A manuscript draft v1, supplementary Track A ZIP, read-only AETHER P0–P11 release package.  
**Authorization:** user approved Track A and selected a separately labelled exploratory B1 diagnostic on independent synthetic states.

## Integrity constraints followed

- P0–P11 source and release archives were treated as read-only.
- No P9 experiment runner was invoked.
- No P9 test seed was replayed, regenerated, or consumed.
- `results/phase9/*`, `results/phase9/P9_TEST_SEED_USAGE.json`, preregistration files, freeze hashes, and original Track A v1 input files were not edited.
- Track A v2 is a separate companion deliverable, not a replacement project release.
- Every new analysis, figure and table is labelled exploratory/post-hoc.

## R1 — B1 exact baseline

- Inspected the preserved E2, E3 Amendment 2 and E5 result schemas.
- E2 stores episode-level summaries only; E3 stores allocator-run aggregates; E5 stores regime/episode summaries. No per-decision posterior parameters or exact-Q vectors are preserved.
- Consequently, the original E2/E3/E5 B1 comparisons and “fraction of reported gap removed” are not reconstructible from archived outputs. This limitation is stated in the manuscript and results JSON.
- Completed a separate synthetic posterior-state diagnostic (300 posterior states; fresh RNG streams; equal rollout budgets over six actions). It is not represented as a P9 re-analysis.

## R2 — budget figure

- Regenerated Figure 1 with exact-greedy zero-rollout reference, 95% posterior-bootstrap intervals, and a companion CSV table.
- Added explicit note that zero rollout simulations is not zero CPU cost.

## R5 — CRR / H5

- Kept the preregistered H5 positive-direction threshold and failed verdict unchanged.
- Recomputed post-hoc two-sided Spearman and Kendall associations, partial rank correlations, and percentile-bootstrap intervals over 120 held-out P10 regimes.
- Documented the theory-consistent reverse sign and the stronger component association without relabelling it confirmatory or causal.
- Preserved the 0/0 CRR status as undefined in the manuscript discussion.

## R6 — EVPI scaling

- Ran a short Arena-N one-step estimator validation using 20 fresh synthetic posterior states and 80 Monte Carlo replicates per M.
- Replaced the prior large Monte Carlo reference with a randomized Sobol quadrature reference (four independent scrambles; 2^14 points per scramble per posterior).
- Reported the estimated reference standard error and clearly separated Arena-N results from the registered T1/E1 H1 result.
- This is a high-precision numerical quadrature reference, not a symbolic closed-form oracle. No confirmatory H1 verdict was changed.

## R9 — citations and readiness

- Audited manuscript references [1]–[22] against publisher, proceedings, arXiv or official PDF records where available.
- Corrected [8], [16], [17]–[22] and expanded metadata for several other references.
- Flagged [2], [15] and [20] as partial/unverified where venue or publication-type details remain unresolved.
- Found that the URL associated with Guez et al. in the repository reference library (`jair/article/view/10715`) resolves to an unrelated JAIR paper. The correct DOI is 10.1613/jair.4117.
- External independent expert review remains pending; this AI audit does not count as that review.

## Validation performed

- Analysis script syntax-checked with `py_compile`.
- Track A analysis script executed successfully using only fresh synthetic RNG streams, read-only AETHER source modules, and the P10 held-out H5 CSV.
- JSON and CSV outputs parsed; three figures generated and inspected.
- No full P0–P11 pytest suite or P9 experiment runner was run as part of Track A.


## Track A v3 closeout work — 30 November 2026

- Verified [2] proceedings metadata: KR 2010, pp. 182–190, ISBN 978-1-57735-451-2.
- Verified [15] final proceedings identity: 2020 IEEE Congress on Evolutionary Computation (CEC), pp. 1–8, DOI 10.1109/CEC48606.2020.9185512. Corrected the previous generic WCCI label to the actual CEC component.
- Verified [20] is Can Eren Sezener's 2018 M.Sc. thesis in Computational Neuroscience at Technische Universität Berlin; arXiv:1811.03035 is the author-uploaded thesis record, not a peer-reviewed conference paper.
- Read and compared the six closest works [3], [6], [13], [14], [17], [18]; details and sources in `related_work_comparison_v3.md`. Added Goodman & Lucas [15] and Sezener [20] clarifications.
- Rewrote Section 2 with method/objective/scope distinctions and explicit missing-baseline limitations.
- Tightened Proposition 1: conditional on data, explicitly averages over computation randomness, states the independence assumption and warns that posterior-sample-dependent action selection may violate it.
- Completed an AI adversarial technical review. This is explicitly not an independent human expert review; external review remains open.
- Created TrackA manuscript v3 and updated BibTeX, reference TSV and publication-readiness assessment.
- No P9 runner or P9 test seed used; no original confirmatory output modified.
