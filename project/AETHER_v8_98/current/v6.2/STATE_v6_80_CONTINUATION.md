# AETHER v6.80 Continuation State

- Active branch: `current/v6.2`; historical P0–P11, Track A, Track B v4/v5 and earlier v6 evidence remain frozen/read-only.
- Base checkpoint: v6.78; v6.79 audit completed.
- Added `src/aether_v6/comparator_pipeline_v680.py` with `PhaseMeasurement`, `PhaseCall`, `PipelinePlan`, and `run_comparator_pipeline`.
- Runner executes ordered callbacks, extracts native counters after each callback returns, measures phase wall/CPU and independent pipeline wall, and delegates fail-closed coverage/provenance/overlap assembly to v6.78.
- Repeated count fields require explicit additive policy; additive fields must be observed in every phase record. No absent counter is imputed as zero.
- Callback or extractor exceptions return no successful assembled record. RSS/GPU remain unknown unless independently measured; process CPU is not process-tree CPU.
- One actual bandit-greedy `select_action` call was tested through the common runner. Production per-family benchmark orchestration is not yet integrated.
- The 33 experiment scripts were left unchanged because they are diagnostic/audit/calibration/reanalysis scripts, not a canonical set of benchmark runners.
- Focused resource/pipeline regression suite: 74 passed across eight modules.
- `compileall`: passed; AST: 165 files passed; JSON: 1,259 files passed.
- Full suite attempted for 600 seconds, timed out at ~47%; NOT VERIFIED.
- No benchmark-scale runs, new seeds, confirmatory experiments, or gate promotions.
- Gate state: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
- Reports: `docs/review/AETHER_v6_79_Comparator_Execution_Boundary_Audit.md`; `docs/review/AETHER_v6_80_Canonical_Comparator_Pipeline_Runner.md`.
- Next: define and review family-specific phase plans/extractors, then integrate one canonical benchmark family at a time. Do not authorize confirmatory runs until gates and independent review permit them.
