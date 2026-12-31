# AETHER Current Status — v8.60 (2026-12-05)

Active development line: `current/v6.2`. v8.51–v8.60 completed a source-aware audit of the published BBRL protocol and added a fail-closed reproduction-manifest checker.

## Completed
- Extracted article-supported design facts: one simulation per MDP in the documented CLI, paired sampled-MDP comparison, offline and per-trajectory online time measurement, and no agent-side hard computation budget.
- Distinguished faithful historical BBRL reproduction from AETHER's prospective matched-resource-budget comparison.
- Audited configuration-selection leakage and required tuning/confirmatory panel separation for grid-selected configurations.
- Added a guard against treating nonsignificance as equivalence without a justified margin and dedicated procedure.
- Added protocol audit module, CLI, evidence JSON, comparison matrix, blocked fixture, documentation and 11 focused tests.

## Validation
- 11/11 new focused tests passed.
- CLI smoke passed; diagnostic JSON parsed; Python source compilation passed.
- Full repository suite not run. No benchmark experiments executed.

## Source boundaries
The PLOS article page supports the protocol facts documented in `docs/AETHER_v8_51_v8_60_BBRL_Source_Protocol_Audit.md`. The exact S2/S3 PDF bytes remain unverified; no immutable native commit/source archive, native build, native execution or parity exists. The source audit does not resolve the GC distribution discrepancy.

## Gate status unchanged
G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

## Next critical actions
1. Retrieve and hash S2/S3 exact PDFs.
2. Pin immutable upstream BBRL commit and obtain exact source archive.
3. Resolve GC fixture discrepancy and verify original exporter.
4. Complete native conformance before reproduction.
5. Keep historical and prospective resource-matched protocols separately labelled.

Active files: `current/v6.2/src/aether_v6/bayes_rl_bbrl_protocol_audit_v851.py`, `current/v6.2/tools/audit_bbrl_protocol_manifest_v851.py`, `current/v6.2/tests/test_bayes_rl_bbrl_protocol_audit_v851_v860.py`.
