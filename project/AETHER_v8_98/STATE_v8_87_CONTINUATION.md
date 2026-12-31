# AETHER continuation state — v8.87

Continue from the complete v8.87 workspace ZIP. Active development remains `current/v6.2`. Preserve all historical/frozen P0–P11, Track A, Track B and earlier checkpoints byte-for-byte.

## v8.87 additions
- Captured public `mcastron/BBRL` repository landing-page evidence: 2.0 release label/date, repository tree labels, commit-count label, GPL-2.0 label and release changelog.
- Recorded v1.4's documented SBOSS `--delta`/`--C` parser bug fix as historical release evidence, without asserting v2.0 parser correctness.
- Added fail-closed provenance record and tests that reject invented SHA pins, source retrieval, supplement retrieval and parser verification.
- Re-attempted S1/S2/S3 and source retrieval; web publisher endpoints were inaccessible and runtime DNS resolution failed.

## Evidence boundaries
- No full immutable commit SHA; no BBRL 2.0 archive bytes; no exact license bytes.
- No S1/S2/S3 PDF bytes; no verified FDM vectors or S3 formula.
- No C++ parser/CMake/dependency inspection, native build, or algorithm parity.
- No confirmatory experiments, tuning sweeps, paper drafting or gate promotion.

## Next substantive batch
1. Try a second independent acquisition route for the 2.0 tag and S1/S2/S3 (e.g. PMC/Europe PMC supplementary package or institutional mirror), retaining original bytes and SHA-256.
2. Resolve the 2.0 tag to a full commit SHA and verify tag-to-commit mapping.
3. Inspect exact parser/defaults, license bytes and CMake graph only after immutable source retrieval.
4. Retrieve S3 and implement its exact paired sampled Z-test as a distinct historical analysis routine; do not substitute a generic paired z-test.
5. Keep BBRL historical reproduction separate from AETHER prospective matched-budget evaluation.
