# AETHER Current Status — v8.70 (2026-12-05)

Active development line: `current/v6.2`. Parent checkpoint: v8.60.

## Completed
- v8.61–v8.70 source, supplement, panel, run-record, configuration-freeze, resource-protocol and composite execution-admission validators.
- Deterministic source-tree inventory and archive/tree digest checks.
- Exact S2/S3 DOI + local PDF-byte + SHA-256 verification requirements.
- Historical one-trajectory-per-MDP and prospective nested-trajectory run-record separation.
- Fail-closed execution admission CLI and adversarial test fixtures.

## Validation
- 74 focused tests passed across six relevant modules.
- CLI smoke correctly returned BLOCKED for the intentionally incomplete source/supplement/native-build fixture (exit code 2).
- Python source compilation passed and all three new JSON diagnostics parsed. A full-tree scan found one pre-existing zero-byte historical JSON placeholder; it was preserved unchanged.
- Full repository test suite not run.
- No benchmark experiments or tuning sweeps executed.

## Source acquisition
The publisher article confirms the BBRL repository and describes it as a C++ library. Direct GitHub REST metadata and direct PLOS S2/S3 PDF endpoints could not be opened through the available retrieval route during this batch. The parent v8.60 archive contains no native BBRL source checkout and no S2/S3 PDF bytes. No commit SHA, archive hash, supplement hash, native build, native execution or parity is claimed.

## Scientific status
The new validators establish artifact and protocol integrity only. They do not establish upstream algorithm parity, historical source revision, measurement accuracy, experiment authorization or confirmatory evidence.

## Gate status unchanged
G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

## Next actions
1. Obtain exact S2/S3 PDFs and immutable BBRL source commit/archive.
2. Verify source tree, license, build graph and original distribution fixture.
3. Complete native CLI/exporter conformance after manual review and explicit authorization.
4. Only then proceed to the preregistered historical reproduction and separate AETHER matched-resource extension.
