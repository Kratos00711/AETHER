# AETHER Current Status — v8.28 (2026-12-05)

Active development line: `current/v6.2`. Latest batch: v8.25–v8.28.

## Completed
- v8.25: Section 3.2 literal confidence interval and conventional mean-interval comparison, with sample-SD and one-trajectory-per-MDP assumptions stated.
- v8.26: immutable-source/native-conformance admission checklist.
- v8.27: integrated Section 3.1 confidence interval and Appendix C paired-Z audit.
- v8.28: S2/S3 and GitHub source retrieval retry; diagnostics, tests, manifests and full-workspace package.

## Statistical source finding
The paper prints `Jbar ± 2*sigma/N` while defining sigma as empirical standard deviation and N as sampled MDP count. A conventional normal-approximation mean interval scales as `z*s/sqrt(N)`. Both are preserved; native exporter behavior is unknown. No silent correction is made.

## Source access
- PLOS article confirms S2 title “MDP distributions in detail” and S3 title “Paired sampled Z-test”.
- ORBi author manuscript and PLOS article expose Section 3.2 formula.
- Supplement PDF bytes were not retrieved in this runtime; consult `diagnostics/bbrl_supplement_and_source_access_v828.json` for exact attempts.
- BBRL immutable commit SHA and source archive remain unresolved. No C++ build, native execution or parity.
- GC FAQ/Appendix B row discrepancy remains unresolved against original native distribution fixture.

## Validation
Focused tests passed (see `diagnostics/BBRL_CI_AUDIT_VALIDATION_v828.json`); AST and JSON validation passed; three CLI smoke checks passed. Full repository suite not run.

## Research gates unchanged
G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

No confirmatory N=500 experiments, tuning campaign, gate promotion, paper drafting, native build or native execution.

Next actions: obtain original S2/S3 PDFs and immutable BBRL commit; compare exact distribution fixtures and native exporter statistics; resolve FAQ/Appendix B GC row discrepancy before any parity claim.
