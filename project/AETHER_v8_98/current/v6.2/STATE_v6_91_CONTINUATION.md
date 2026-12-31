# AETHER v6.91 Continuation State

- Active branch: `current/v6.2`.
- Base checkpoint: v6.90.
- Current checkpoint: v6.91.
- BMPS protocol now accepts explicit injected `episode_runner` and `phase_runner` hooks; existing callers retain default behavior.
- Authentic phase boundaries are recorded for tuning/GP proposal, training, shortlist validation, and held-out test.
- New `bmps_pipeline_v691.run_bmps_full_pipeline` composes the entire budget-separated BMPS development protocol through `PipelineRecorder`.
- Temporary module-global patching is removed from the new adapter; independent concurrent calls pass regression coverage.
- `PipelineRecorder.run_phase` supports post-call metric and native-counter extraction.
- Actual episode computation counts determine posterior arm draws and inference decisions; training/validation/test episode counts remain separately attributed.
- Selected integration suite: 80 passed; one existing sklearn GP convergence warning. Compileall passed; AST 173 files and JSON 1,263 files parsed without errors.
- No benchmark-scale/confirmatory runs, no tuning campaign, no gate promotion.
- Full integrated suite NOT RUN / NOT VERIFIED. Prior isolated resource-harness timeout remains NOT VERIFIED.
- CPU is process CPU; peak RSS/GPU memory remain unmeasured. Shortlist budget ambiguity remains explicit.
- Gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
- Next: audit exact-DP full execution path and feasibility/resource contract, integrate exact-DP pipeline, then DQN lifecycle.
- Preserve all historical/frozen evidence and previous checkpoints.
