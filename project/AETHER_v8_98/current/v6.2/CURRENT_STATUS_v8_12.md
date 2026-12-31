# AETHER current status — v8.12

Active branch: `current/v6.2`. Parent checkpoint: v8.08. Latest batch: v8.09–v8.12.

## Delivered
- **v8.09:** multi-endpoint GitHub source acquisition with REST/Atom commit resolution, immutable full-SHA archive fallbacks, HTTPS host allowlist, pre-follow redirect checks, size bounds and safe ingestion.
- **v8.10:** source/license/CMake inventory audit with agent-class discovery and GPL-2.0 obligations checklist. No legal-compliance conclusion.
- **v8.11:** blocked-by-default native conformance plan, source-line evidence requirements, SBOSS `--delta`/`--C` sentinel contract and verified-source CLI mapping guard.
- **v8.12:** deterministic synthetic differential fixture pack for BEB-KN, SBOSS and BFS3/FSSS, v8.01 protocol envelope integration, semantic/metric/action comparator.

## Source acquisition outcome
Live source retrieval was attempted. Both `api.github.com` and `github.com` failed DNS resolution before returning a response. No immutable commit SHA, archive bytes, archive SHA-256, source tree fingerprint, source audit, or native binary was obtained. This is a runtime network limitation, not evidence of upstream unavailability.

The public GitHub repository page shows BBRL as a C++ Bayesian-RL library, `master`, 104 commits, `src/`, scripts/docs/distributions/templates, CMake, and GPL-2.0 metadata. Its changelog records BFS3/SBOSS/BEB additions and the SBOSS `--delta`/`--C` parser fix. The source tree and raw files could not be opened.

## Validation
- New batch tests: **16 passed**.
- Tests are mocked or synthetic where source bytes are absent; they do not establish upstream parser behavior or algorithm parity.
- No C++ build, CTest, native execution, confirmatory experiment or matched-budget scientific comparison was run.
- Focused Bayesian-RL selection (`tests/test_bayes_rl*.py`): **220 passed in 6.33s**. Full repository suite not run in this batch.

## Research gates — unchanged
- G0: OPEN
- G1: NOT PASSED
- G2: OPEN / INCOMPLETE
- G3: OPEN / NOT DEMONSTRATED
- G4: OPEN / NOT PASSED
- G5: OPEN / INCOMPLETE
- G6: NOT FROZEN
