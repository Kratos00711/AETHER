# AETHER Current Status — v8.81 (2026-12-05)

Active development line: `current/v6.2`. Parent checkpoint: v8.80.

## Completed v8.81 — local BBRL source conformance admission

- Added `bayes_rl_bbrl_local_conformance_v881.py`, composing the existing safe source ZIP extractor, source-tree manifest, GPL text check, C++ lexical inventory, and build-system reconnaissance.
- Added `audit_bbrl_local_bundle_v881.py` for a user-supplied or later-acquired source ZIP.
- Provenance is fail-closed: a bare commit SHA or filename is not enough. A supplied v8.80 intake record must be marked valid and match the exact source archive SHA-256, extracted tree digest, full commit SHA, and required retrieval metadata.
- Added hash-anchored observations for BFS3Agent, SBOSSAgent, BEBAgent, `--delta`, `--C`, CMake files/references, CI metadata, and submodule metadata. These are explicitly lexical observations, not proof of parser wiring or algorithm semantics.
- Added an explicit native-conformance plan. It remains blocked unless source provenance and source prerequisites are established; SBOSS parser source-line evidence remains a separate requirement.
- Optional S2/S3 inputs are role-bound separately and receive only the existing PDF signature/size/hash check. No PDF text review is claimed.
- Added six local-bundle tests covering lexical-only scope, unverified commit labels, missing class names, archive/tree provenance mismatch, separate supplement roles, and strict JSON output.

## Source availability

The canonical BBRL GitHub API and PLOS S2/S3 endpoints were retried from the container. Both remain unreachable because DNS resolution fails (`Temporary failure in name resolution`). No upstream source archive, immutable commit SHA, S2 PDF, or S3 PDF was acquired in this batch. The new local auditor therefore has not been run against genuine upstream bytes.

## Validation

- Full BBRL-focused test selection: **232 passed, 927 deselected** in 7.30 s. This is not the full repository suite.
- New local-conformance tests plus v8.71–v8.80 source-intake tests: **14 passed** in 0.13 s.
- `compileall` passed for the new module and CLI; CLI help invocation passed.
- Parent v8.80 manifest: 4,402 entries, **0 missing, 0 modified** after restoring test/cache side effects from the original parent ZIP.
- No native CMake configure, compiler invocation, native execution, parity test, experiment, tuning campaign, or gate promotion.

## Scientific status — unchanged

G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.
