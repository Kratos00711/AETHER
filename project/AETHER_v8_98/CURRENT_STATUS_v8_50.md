# AETHER Current Status — v8.50 (2026-12-05)

Active development line remains `current/v6.2`. This batch covers v8.29–v8.50 and integrates ten statistical-integrity workstreams plus the release/validation checkpoints.

## Completed in this batch
- MDP-level inferential-unit and repeated-trajectory audit.
- Exact paired-MDP alignment and direction control.
- Deterministic paired percentile bootstrap confidence interval.
- Exact/Monte Carlo paired sign-flip test with explicit assumptions.
- Holm family-wise error adjustment.
- Paired effect-size reporting with JSON-safe zero-variance handling.
- Missingness, unexpected-record and duplicate-record fail-closed audit.
- Normal-approximation paired sample-size planning utility.
- Seed/RNG provenance record.
- Preregistration admission contract.
- Integrated analysis report and CLI.
- Documentation, diagnostics, tests and full-workspace release package.

## Validation
- New v8.29–v8.50 tests: 17 passed.
- Existing v8.21–v8.23 tests: 8 passed.
- Existing v8.25–v8.27 tests: 4 passed.
- Combined focused tests: 29 passed.
- CLI synthetic-fixture smoke: `ANALYSIS_READY_NOT_GATE_PASS`.
- AST and diagnostic JSON validation: passed.
- Full repository test suite: not run.

## Source and native conformance
The upstream `mcastron/BBRL` repository landing page is now inspectable and confirms a public `master` branch, 104 commits, 13 releases, BBRL 2.0 (2016-02-18), GPL-2.0 label and a C++-dominant codebase. The commit history, distribution folder and release detail links could not be opened by the retrieval layer. No immutable commit SHA, source archive hash, native build, native execution or parity was established. S2/S3 supplement bytes remain unacquired. GC FAQ/Appendix B discrepancy remains unresolved.

## Interpretation boundary
All statistical guardrail code is AETHER-authored independent analysis tooling. It is not a native BBRL implementation and does not settle original exporter formula semantics. The synthetic CLI fixture is a software smoke test, not experimental evidence. `ANALYSIS_READY_NOT_GATE_PASS` is not a research gate pass.

## Research gates unchanged
G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

No confirmatory N=500 experiment, tuning campaign, paper drafting, native build/execution or gate promotion was performed.

## Next critical dependencies
1. Obtain exact S2/S3 PDFs and record their SHA-256 hashes.
2. Pin an immutable BBRL commit and retrieve its exact source archive.
3. Resolve the GC distribution row discrepancy using native distribution fixtures.
4. Compare native exporter statistical calculations against the paper and the AETHER audit.
5. Run only an explicitly authorized, preregistered reproduction after source conformance admission.
