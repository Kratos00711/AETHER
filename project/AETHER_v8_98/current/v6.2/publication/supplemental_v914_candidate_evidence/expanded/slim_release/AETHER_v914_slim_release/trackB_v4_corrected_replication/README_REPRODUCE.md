# AETHER Track B v4 — corrected internal replication package (v9.13)

This package contains a corrected internal replication and audit of Track B v4. It does not overwrite the frozen v4 source or historical execution artifacts.

## Important classification

- The original v4 G1 and H2 evaluators used latent quality when valuing policies, rather than the observed screen. The original G4 depth-3 evaluator had the same information-leakage defect.
- Those original affected numerical estimates are preserved in `historical/TrackB_release_v4/` but are not used as valid evidence for public-observation policy performance.
- `prospective_replication_protocol.md` and `g4_correction_addendum.md` were written before generating the new seed families.
- The corrected runs use fresh seeds and a standalone implementation that does not import the original v4 evaluators or analysis script.
- This is an internal independent-implementation/clean-room reproduction, not a reproduction by an unaffiliated external laboratory.

## Environment

- Python 3.13.5
- NumPy 2.3.5
- SciPy 1.17.0
- pytest 9.0.2 (tests only)
- XeLaTeX and Pandoc are needed only to regenerate the PDF proof.

Install the Python dependencies:

```bash
python -m pip install -r requirements.txt
```

## Reproduce corrected experiment outputs

From this directory:

```bash
python run_independent_replication.py
python run_corrected_g4.py
pytest -q test_independent_audit.py
```

The scripts use the seed manifests already supplied. They do not generate new seeds when a manifest exists. Do not delete or replace the manifests if you want byte-identical raw outcomes.

Expected deterministic raw outcome files:

- `results/G1_raw.json`
- `results/G2_raw.json`
- `results/G3_raw.json`
- `results/H2_raw.json`
- `results/H3_H4_raw.json`
- `results/corrected_G4_results.json`

The five raw experiment outcome JSONs and the corrected G4 result were reproduced byte-for-byte in a separate clean-room directory. Timing summaries are machine- and load-dependent and should not be expected to match byte-for-byte.

## Rebuild the paper proof

```bash
pandoc --from=markdown+tex_math_single_backslash \
  TrackB_v4_Corrected_Replication_Manuscript_Draft_v9_13.md \
  --standalone --pdf-engine=xelatex \
  -V geometry:margin=1in -V fontsize=10pt \
  -o TrackB_v4_Corrected_Replication_Draft_v9_13.pdf
```

This is a generic internal proof, not a venue-formatted submission. Choose the venue before applying its style, page limit, anonymity rules, checklist and supplementary-material policy.

## Files

- `prospective_replication_protocol.md`: corrected replication protocol, frozen before fresh replication seed generation.
- `g4_correction_addendum.md`: corrected development-only G4 procedure.
- `V9_13_REPLICATION_SEED_MANIFEST.json`, `G4_CORRECTED_SEED_MANIFEST.json`: fresh seeds and protocol bindings.
- `run_independent_replication.py`, `run_corrected_g4.py`: standalone implementation.
- `results/`: raw outcomes, statistical summary, audit records and test logs.
- `V9_13_EVIDENCE_AND_CLAIM_REGISTER.json`: claim-to-evidence map.
- `V9_13_GATE_STATUS.json`: six publication gate statuses and remaining author-owned tasks.
- `V9_13_LITERATURE_AND_VENUE_REVIEW.md`: related-work and venue-policy audit.
- `TrackB_v4_Corrected_Replication_Manuscript_Draft_v9_13.md` and PDF: corrected draft, not final submission.

## Scientific boundaries

The results support only the specified synthetic complementary-parity and four-project environments. They do not establish real-world generalization or superiority over BMPS, dynamic VOC, canonical IDS, or independent BAMCP. H3 and H4 share the same reward estimand; H4 adds a timing gate and is not an independent reward replication.
