# AETHER v6.14 — KG horizon applicability audit

Date: 2026-12-01

The active v6 line now explicitly distinguishes exact one-step KG from exact multi-step finite-horizon planning. An independent two-step DP counterexample verifies that the myopic KG choice can differ from the multi-step optimal first action. `kg_values` also rejects malformed/non-finite/nonpositive Beta posterior parameters. Targeted KG tests: 11 passed; compileall passed.

G0 awaiting independent review; G1 not passed; G2–G5 open; G6 not frozen. No confirmatory seeds generated. See `current/v6.2/docs/KG_Horizon_Applicability_Audit_v6_14.md` and `current/v6.2/STATE.md`.
