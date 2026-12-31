# AETHER v9.11 — Final Paper Preparation and Claim-to-Evidence Audit

**Active branch:** `current/v6.2`  
**Checkpoint:** v9.11  
**Date:** 2026-12-06  
**Scope:** Track B v4 faculty manuscript converted into a submission-oriented Markdown/LaTeX package; claim-to-evidence traceability, reference metadata review, figure packaging, and reproducibility boundary checks. Historical source drafts and frozen evidence remain unchanged.

## Executive result

The Track B v4 manuscript now has a clean Overleaf-ready XeLaTeX package with all seven figures, a BibTeX metadata companion, a claim-to-evidence register, a reference metadata audit, and a PDF proof. The clean manuscript omits AI-tool discussion in line with the project drafting instruction. Author identity and institutional declarations remain placeholders; no authorship is inferred. The source faculty draft was not modified.

This is manuscript preparation, not a new experiment or independent reproduction. The reported Track B v4 results remain the frozen confirmatory study's results in its designed synthetic environment. They do not establish external validity or superiority over excluded methods. Track A's negative results remain separate and unpooled. The later BBRL confirmatory BEB/BFS3 matrix remains unexecuted and is not represented as completed by this manuscript package.

## 16 substantive tasks completed

1. Reopened the full v9.10 workspace archive and restored the complete integrated project before editing.
2. Identified the active `current/v6.2` line and preserved historical/frozen directories.
3. Reopened the current Track B v4 faculty manuscript as the exact source artifact.
4. Rechecked the manuscript's study identity and separation from Track A and Track B v1–v3.
5. Re-ran the existing eight-anchor headline claim audit against frozen confirmatory JSON; passed.
6. Created a clean submission Markdown draft without modifying the faculty source draft.
7. Removed AI-tool discussion from the clean manuscript draft per project instruction; venue-specific declarations remain an author responsibility outside this text.
8. Converted the complete draft to standalone LaTeX using Pandoc.
9. Packaged all seven original manuscript figures and connected them to the LaTeX source.
10. Compiled the 15-page paper proof twice with XeLaTeX; compilation passed.
11. Created a BibTeX metadata companion for all 16 cited references while retaining the draft's numeric inline references pending venue-style selection.
12. Cross-checked the four 2026 preprint records [13]–[16] against public indexed metadata.
13. Corrected the author order for reference [16] and expanded author metadata for the recent preprints.
14. Created a claim-to-evidence register for G1, G2, G3, H2, H3, H4, and the comparator-scope limitation.
15. Added fail-closed package validation and regression tests for missing artifacts, figure links, claim qualifications, and reference metadata.
16. Generated current status, continuation state, package checksums, and a full-workspace release archive.

## Validation

- New v9.11 tests: **4 passed**.
- Combined v9.09/v9.10/v9.11 focused tests: **31 passed**.
- Broader focused BBRL/evidence/paper regression: **536 passed, 933 deselected**.
- Existing frozen Track B v4 headline-claim audit: **PASS** (8 numerical anchors, gate flags, and ledger counts match frozen result JSON).
- XeLaTeX: **PASS**, 15-page PDF proof.
- Seven manuscript figures packaged; LaTeX figure paths validated.
- Reference metadata audit: four recent preprints checked; [16] author order corrected.

## Manuscript scope and limitations preserved

- G1: full-horizon advantage in the designed complementary-parity chain only.
- G2: estimator calibration against exact small-instance targets only.
- G3: privileged latent-quality oracle headroom diagnostic only.
- H2: registered query price and frozen stopping policy; high-cost inability to skip the initial screen remains disclosed.
- H3: posterior-conditioned allocator versus the preregistered equal-share baseline in the synthetic setting.
- H4: same reward estimand as H3 plus a timing gate; not an independent reward replication.
- G4: restricted comparator set; BMPS, dynamic VOC, canonical IDS, and independent BAMCP remain excluded.
- Track A's five failed registered hypotheses remain historical negative evidence and are not repaired or pooled.
- The separate BBRL BEB/BFS3 12-condition confirmatory matrix remains unexecuted; no BBRL confirmation claim is made.

## Remaining author/submission gates

1. Complete author names, affiliations, contribution statements, funding, conflicts, and institutional declarations.
2. Select a target venue and apply its exact template, anonymization, citation style, page/word limits, and artifact policy.
3. Convert the inline numeric references to the venue's chosen BibTeX style if required; the `.bib` companion is supplied but not wired to `\cite{}` yet.
4. Have co-authors/supervisor independently review equations, statistical interpretation, baselines, and all numerical claims.
5. Complete institutional IP/public-release approvals and independent clean-room reproduction.
6. Decide and document any venue-required AI-use declaration separately from the clean manuscript text.
7. Resolve the independent BBRL confirmatory/statistical blockers before making claims about that separate line of work.

## Package

`current/v6.2/publication/v9_11_final_paper_preparation/` contains `main.tex`, `main.pdf`, the Markdown source, seven figures, `references.bib`, README, claim register, reference metadata audit, and package checksum manifest.

**Release status:** paper-preparation package complete; submission readiness remains conditional on author review, venue selection, institutional approvals, and independent reproduction.
