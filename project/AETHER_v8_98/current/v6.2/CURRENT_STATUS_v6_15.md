# AETHER v6.15 — current status

- Audited BMPS horizon semantics against Callaway et al. (UAI 2018): `h` is total metalevel actions and the final action must be STOP, so at most `h-1` computations are allowed.
- Repaired one-parameter BMPS episode evaluation, multi-option BMPS episodes, shared policy episode evaluation, and exact metalevel DP to enforce `h-1` computation opportunities.
- Changed multi-option BMPS tuning helper default horizon from development convenience 12 to paper horizon 25; this does not imply the paper BO budget has been reproduced.
- Added horizon edge-case and forced-full-deliberation regression tests.
- Targeted BMPS tests: **16 passed in 1.07s**.
- Full package suite attempted; exceeded 300-second limit at approximately 52% progress. Full-suite status: **NOT VERIFIED**.
- Python compileall status recorded after source changes; no confirmatory seeds generated.
- G0 awaiting independent human review; G1 not passed; G2–G5 open/incomplete; G6 not frozen. G4 remains OPEN / NOT PASSED.
- Resume from this file, `docs/BMPS_Horizon_Fidelity_Audit_v6_15.md`, `STATE.md`, and `governance/GATE_LEDGER.md`.
