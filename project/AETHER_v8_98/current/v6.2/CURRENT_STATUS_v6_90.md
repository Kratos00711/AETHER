# AETHER v6.90 — Current Status

**Latest checkpoint:** v6.90 (4 December 2026), based on v6.89.

Completed:
- Audited BMPS budget-separated protocol and v6.69 instrumentation.
- Bound protocol seed to `ExecutionContext.algorithm_seed`.
- Verified exact generated held-out test seed manifest against context provenance.
- Rejected boolean/non-integral protocol budget inputs before coercion.
- Hardened BMPS episode computation counter validation.
- Clarified that `tuning_seconds` is residual orchestration (including GP proposal/fitting, seed generation, ranking and bookkeeping), not a pure GP timer.
- Focused BMPS suite: 54 passed; broader selected BMPS/pipeline/bandit/VOC/BAMCP/UCT suite: 81 passed, 1 sklearn GP convergence warning. Compileall passed; AST 171 files and JSON 1,263 files parsed without errors.

Not completed / not verified:
- BMPS is not yet integrated as authentic phase calls through the v6.80 common comparator pipeline.
- Global-patching instrumentation retains a process-local serial-use limitation.
- Full integrated suite NOT RUN / NOT VERIFIED.
- Isolated resource-harness suite from v6.89 remains NOT VERIFIED after timeout.
- No benchmark-scale, confirmatory, or publication-confirmatory run; no tuning campaign or gate promotion.

Comparator integration: bandit, Gaussian-tree VOC, Arena BAMCP search call, Chain Arena BAMCP search call and generic finite-horizon UCT search call remain development-level integrations. BMPS full common-pipeline integration, exact DP full pipeline and DQN full lifecycle remain pending.

Gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

See `docs/review/AETHER_v6_90_BMPS_Protocol_Provenance_Audit.md` and `STATE_v6_90_CONTINUATION.md`.
