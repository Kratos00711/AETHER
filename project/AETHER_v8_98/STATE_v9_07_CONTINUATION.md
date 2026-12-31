# Continuation State — v9.07

Resume from this full workspace. Preserve active branch `current/v6.2`; keep P0–P11 and Track A frozen.

## v9.07 additions
- `current/v6.2/src/aether_v6/bbrl_confirmatory_protocol_v907.py`
- `current/v6.2/tests/test_bbrl_confirmatory_protocol_v907.py`
- `external_evidence/BBRL/confirmatory_protocol_v907/V9_07_FROZEN_CONFIRMATORY_PROTOCOL.json`
- `external_evidence/BBRL/confirmatory_protocol_v907/V9_07_ARTIFACT_REVALIDATION.json`
- `external_evidence/BBRL/confirmatory_protocol_v907/V9_07_CONFIRMATORY_ADMISSION_GATE.json`
- `AETHER_v9_07_Confirmatory_Protocol_and_Admission.md`

## Validation
- New v9.07 tests: 19 passed.
- Focused BBRL/resource regression: 504 passed, 908 deselected.
- compileall passed.
- Four artifact bindings revalidated successfully.

## Admission decision
The confirmatory gate is intentionally BLOCKED. The current GC pilot input has 30 MDPs, not the planned 500, and the 500-MDP allocation scope (per condition/per environment/overall) is not confirmed by the primary protocol evidence available in this workspace. Do not launch or label the pilot confirmatory until this is resolved.

## Operational protocol
Serial execution, one thread per condition, 300-second per-condition wall cap, 3600-second batch cap, 100-ms RSS sampling, and at most one infrastructure-only retry are frozen as operational safeguards. These are not claimed to be paper-method parameters. Timeouts and parser/scientific failures are not automatically retried.

## Outstanding gaps
- Confirm 500-MDP allocation scope from the primary registered protocol/manuscript/supplement.
- Execute the actual confirmatory benchmark only after admission.
- Independent reproduction and statistical analysis.
- S3 notation ambiguity; F6 timeout; GAP-06 safe-simulation discrepancy; final paper.
- Shared native work counter still absent; no compute-normalized BEB/BFS3 claim.
