# AETHER — Complete Research Project Release (P0–P11 + Track A v3)

This bundle combines the original integrated AETHER P0–P11 research release with the subsequent Track A v3 analytical and manuscript closeout. It is intended to be the consolidated handoff for the project.

## Contents

- `AETHER_Research/` — the original P0–P11 repository, including source code, tests, configs, preregistration, experiment outputs, reports, figures, and Git history as supplied in the integrated release archive.
- `TrackA_v3/` — the Track A extension: exploratory analysis code, outputs, figures, verified-reference records, related-work comparison, technical adversarial review, revision history, publication-readiness checklist, and manuscript drafts v2/v3.

## How the two parts relate

Track A is an extension of the P0–P11 AETHER project, not a replacement for it. The original P0–P11 records and confirmatory results are retained unchanged. Track A adds post-project analysis and publication-focused interpretation. Exploratory Track A analyses must not be described as P9 confirmatory results.

## Reproducibility

1. Start with `AETHER_Research/README.md` and its environment/installation instructions.
2. Run the original project tests using the documented project commands and pinned environment.
3. Track A analysis instructions are in `TrackA_v3/README.md`; the analysis script is `TrackA_v3/analysis/trackA_exploratory_analysis.py`.
4. Consult `TrackA_v3/docs/analysis_run_manifest.json` and `TrackA_v3/docs/TrackA_v3_SHA256SUMS.txt` for Track A run and integrity details.
5. The original P0–P11 checksums and test records remain in `AETHER_Research/`.

## Scientific and publication status

The project artifacts are consolidated here. This does **not** mean that all registered hypotheses succeeded or that the manuscript has been accepted/published. The manuscript reports the registered outcomes, including failed primary gates, and distinguishes exploratory analyses. The Track A publication-readiness checklist identifies remaining author-side and venue-side tasks, including independent human expert review, author declarations, permissions, target-venue selection, and venue formatting.

## Preservation note

The source archives were extracted and combined without editing the original P0–P11 repository contents or the Track A v3 contents. This top-level README is an integration guide added for this combined handoff.
