# AETHER Current Status — v8.80 (2026-12-05)

Active development line: `current/v6.2`. Parent checkpoint: v8.70.

## Completed v8.71–v8.80
- Added network-enabled immutable-commit source acquisition for canonical BBRL.
- Selected release tag `2.0` as a candidate based on the public repository release page; no claim that it is the exact historical experiment revision.
- Added safe ZIP extraction, CRC checking, traversal/symlink/duplicate rejection, expanded-size and file-count limits.
- Added deterministic source-tree SHA-256 manifest, archive-to-extracted-tree equality check, and GPL-2.0 text/license digest audit.
- Added DOI-bound S2/S3 retrieval and PDF signature/hash checks.
- Added provenance record for API URLs, immutable commit, archive, supplements and retrieval timestamp.
- Added offline adversarial tests and run instructions.

## Public evidence and acquisition status
The PLOS article confirms S2/S3 titles and DOIs, the canonical BBRL repository, and the historical experiment command with `--n_simulations_per_mdp 1`. The GitHub repository page identifies BBRL as C++ and lists GPL-2.0 and release 2.0 (2016-02-18). In this container, `github.com` and `journals.plos.org` DNS resolution failed. No source archive, S2/S3 PDF bytes, or immutable commit SHA was acquired.

## Validation
- New focused source-intake tests: 8 passed.
- Combined source-intake + v8.61–v8.70 admission tests: 34 passed in 0.13 s.
- Python compilation passed for the new module and CLI.
- Live acquisition CLI executed and failed closed with DNS resolution error; no bytes or SHA were fabricated.
- All 4,394 parent-manifest files reverified byte-for-byte after restoring a pytest cache side effect.
- No native build/execution/parity.
- No benchmark or confirmatory experiment.
- Full repository test suite not run.

## Scientific status
Artifact-intake tooling is improved; scientific gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
