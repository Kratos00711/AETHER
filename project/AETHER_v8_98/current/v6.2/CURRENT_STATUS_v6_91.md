# AETHER v6.91 — Current Status

**Latest checkpoint:** v6.91 (4 December 2026), based on v6.90.

Completed:
- Replaced BMPS protocol module-global instrumentation patching with explicit injected episode-runner and phase-runner hooks.
- Exposed authentic tuning/GP proposal, training, shortlist validation, and held-out test execution boundaries.
- Added `src/aether_v6/bmps_pipeline_v691.py` to integrate the complete budget-separated BMPS development protocol through the v6.80 `PipelineRecorder`.
- Added post-call metric/native-counter extractors to `PipelineRecorder.run_phase`; static callers remain compatible.
- Episode computation counters, posterior arm draws, inference decisions, training episodes, validation episodes and test episodes are captured without fabricating a test episode from a search/decision call.
- Test seed manifest and algorithm seed are bound to `ExecutionContext`.
- Selected integration suite: 80 passed, 1 existing sklearn GP convergence warning. Compileall passed; AST 173 files and JSON 1,263 files parsed without errors.

Not completed / not verified:
- Full integrated test suite NOT RUN / NOT VERIFIED.
- Isolated resource-harness suite from v6.89 remains NOT VERIFIED after timeout.
- No benchmark-scale, confirmatory, or publication-confirmatory run; no tuning campaign or gate promotion.
- In-process CPU is process CPU; peak RSS/GPU memory remain unmeasured.
- BMPS shortlist budget source ambiguity (per-candidate vs pooled total) remains an explicit variant, not resolved.
- Exact DP full pipeline and DQN full lifecycle remain pending.

Comparator integration: bandit, Gaussian-tree VOC, Arena BAMCP search call, Chain Arena BAMCP search call, generic finite-horizon UCT search call, and now BMPS budget-separated full protocol have development-level pipeline instrumentation. This does not establish resource parity or scientific superiority.

Gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

See `docs/review/AETHER_v6_91_BMPS_Hook_Based_Pipeline_Integration.md` and `STATE_v6_91_CONTINUATION.md`.
