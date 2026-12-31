# AETHER Current Status — v8.24 (2026-12-05)

Active branch: `current/v6.2`. Latest batch: v8.21–v8.24.

## Completed
- v8.21: Appendix B GC/GDL/Grid FDM transition-weight tensors and source-specific discrepancy ledger.
- v8.22: Appendix C paired one-sided sampled Z-test with explicit source-ambiguity modes.
- v8.23: supplement/source-access evidence reconciliation.
- v8.24: integrated audit, CLI, diagnostics, tests and status.

## Validation
- Focused tests: passed (see terminal validation record in batch documentation).
- New Python files: AST parse passed.
- New JSON diagnostics: parse passed.
- Full repository test suite: not run.

## Source limitations
- Main author manuscript accessible via ORBi; Appendix B/C used.
- S2/S3 supplement landing-page titles verified, but supplement PDF bytes not downloaded because runtime DNS resolution failed for `journals.plos.org`.
- Upstream BBRL immutable commit SHA unresolved; no source archive, C++ build or native execution.
- No native parser/serialization parity.

## Important unresolved discrepancies
- v8.15 FAQ GC row 5 `[1,0,0,0,1]` versus Appendix B `[1,1,0,0,1]`; preserved as separate source records.
- Appendix C calls mean squared deviation a standard deviation estimate; code exposes both literal and conventional interpretations.

## Research gates unchanged
G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

No confirmatory experiments, tuning campaign, gate promotion or paper drafting.

Next: obtain S2/S3 PDFs and immutable BBRL commit when network is available; resolve FAQ/Appendix B row discrepancy against native distribution fixture before parity.
