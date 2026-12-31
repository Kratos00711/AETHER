# AETHER v7.16 — Manuscript-to-Evidence Consistency Audit

**Date:** 4 December 2026  
**Classification:** deterministic data consistency check; not independent reproduction.

Added `audit_trackb_v4_claims.py` and a regression test. The audit checks the confirmatory summary and analysis JSON for:
- confirmatory gate flags;
- 356 consumed primary roots, zero reserve roots used, and 39 unused reserves;
- G1 effect and interval;
- G3 oracle/equal diagnostic;
- H2 effect and mean query count;
- H3 effect;
- H4 p95 latency;
- explicit H3/H4 shared-estimand qualification.

The audit is intentionally narrow. It verifies that the selected headline values in the frozen JSON have not drifted during manuscript preparation. It does not rerun the experiment, prove algorithm fidelity, or replace independent reproduction.

**Validation:** run `python publication/faculty_draft_2026-12-04/audit_trackb_v4_claims.py --execution-dir historical/TrackB_release_v4/execution` from the workspace root. Expected output is PASS.
