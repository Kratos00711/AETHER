# AETHER — Final Research Release (30 November 2026)

This package preserves the historical research record and adds the completed Track B v4 confirmatory study and publication drafts.

## Directory map

- `frozen/`: the original Track B v4 preregistration/freeze archive, unchanged.
- `frozen_source/`: extracted mirror of that exact archive, for inspection and local reproduction.
- `execution/`: separate confirmatory execution ledger, raw outcomes, statistical analyses, post-run integrity audit, exploratory datasets, scripts, figures, robustness reports, manuscripts and submission checklist.
- `project_docs/`: full AETHER dossier addendum and the historical pre-confirmatory dossier.

## Canonical decisions

- Track A P0–P11: all five registered primary hypotheses failed; E6 is a bounded synthetic positive result.
- Track B v1–v3: historical failures remain preserved and unpooled.
- Track B v4: G1, G2, G3 and H2/H3/H4 confirmatory criteria passed; G4 passed under a restricted comparator scope; G6 technical freeze and post-run integrity audit passed.
- G3 is a latent-quality oracle diagnostic, not a deployable policy result.
- G4 excludes BMPS, dynamic VOC, canonical IDS and independent BAMCP; no superiority claim over them is supported.
- All v4 positive results concern a deliberately designed synthetic complementary-parity environment.

## Execution and seed ledger

The frozen seed ledger inside the freeze package remains in its original all-unused state. Confirmatory consumption is recorded in `execution/seed_use_ledger_v4_execution.json`, a separate mutable copy. It records 356 primary roots consumed once and 39 reserves unused. The frozen archive itself was not modified.

## Reproduction

From `frozen_source/AETHER_TrackB_Redesign_v4/`:

```bash
PYTHONPATH=src python scripts/verify_freeze_v4.py
PYTHONPATH=src python -m pytest -q -p no:cacheprovider tests
```

From `execution/`:

```bash
python confirmatory/analyze_confirmatory_v4.py
python confirmatory/audit_postrun_v4.py
python confirmatory/final_release_validation.py
```

The confirmatory runner is included for audit/reference; do not rerun it against the consumed execution ledger or reuse any confirmatory root. The exploratory scripts use distinct post-confirmatory seed manifests and remain explicitly exploratory.

## Important publication boundary

The manuscripts are internal drafts, not submitted papers. Independent domain-expert review, independent reproduction, final author/affiliation/contribution/funding/conflict statements, institutional AI-use approval, IP/release permissions, venue selection and formatting, and final co-author approval remain pending. Do not describe this package as externally peer-reviewed or publication-accepted.
