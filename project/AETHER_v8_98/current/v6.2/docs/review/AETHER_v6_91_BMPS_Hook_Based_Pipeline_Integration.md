# AETHER v6.91 — BMPS hook-based full-pipeline integration

**Date:** 2026-12-04  
**Base:** v6.90  
**Active branch:** `current/v6.2`

## Objective
Replace v6.69's temporary module-global patching with explicit protocol hooks and integrate the complete budget-separated BMPS development protocol into the v6.80 sequential pipeline recorder.

## Implementation

1. `bmps_protocol._evaluate` now accepts an optional injected `episode_runner`; the default remains the original `run_bmps_multi_episode` implementation, preserving existing callers.
2. `run_bmps_multi_paper_protocol` accepts optional `episode_runner` and `phase_runner` callbacks. Real execution boundaries are exposed for:
   - BO proposal / GP fitting (`tuning`)
   - each BO candidate training batch (`training`)
   - each shortlist validation batch (`validation`)
   - final held-out evaluation (`test`)
   Ranking and winner selection are also explicitly assigned to `tuning`.
3. Added `bmps_pipeline_v691.run_bmps_full_pipeline`, which uses injected callbacks and `PipelineRecorder`. It does not mutate module globals and can execute independent calls concurrently, subject to caller-supplied resource limits.
4. Episode computation counts are observed from actual episode return values. Posterior arm draws and decision counts are calculated from the observed computation count plus the terminal STOP decision. Training and shortlist episode counts are phase-attributed and aggregated; held-out test count remains single-phase.
5. The test seed manifest is reconstructed and checked against `ExecutionContext` before execution. The algorithm seed must match context provenance.
6. `PipelineRecorder.run_phase` now accepts post-call metric and native-count extractors. This allows counters produced during the phase to be measured after the callback returns, rather than guessed before execution. Existing static callers remain compatible.

## Validation

- BMPS hook/pipeline + protocol + resource-accounting + tuning-instrumentation + common-pipeline + assembly + bandit + VOC + BAMCP/UCT selected suite: **80 passed**.
- One existing sklearn Gaussian-process convergence warning remains in the legacy protocol test; no test failed because of it.
- `compileall` for `src`, `tests`, `experiments`: passed.
- AST parse: 173 Python files, zero errors.
- JSON parse: 1,263 JSON files, zero errors.
- New tests cover full phase presence, count attribution, seed-manifest mismatch, absence of global patching, direct injected runner use, and concurrent independent calls.

## Scope and limitations

- This is a development-level full-protocol instrumentation integration, not a publication-grade replication or resource-parity demonstration.
- The existing BO settings and shortlist interpretation remain declared implementation variants; the source ambiguity between per-candidate and pooled shortlist budgets is not resolved by this engineering change.
- `cpu_seconds` is process CPU; peak RSS/GPU memory remain unmeasured by this in-process adapter.
- The adapter does not prove author-code fidelity, equal wall-clock parity with other methods, or confirmatory status.
- No benchmark-scale run, confirmatory seed, tuning campaign, or gate promotion was performed.
- Full integrated test suite remains NOT RUN / NOT VERIFIED. The prior isolated resource-harness timeout remains NOT VERIFIED.

## Gate state
Unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

## Next
Audit the exact-DP implementation and its feasibility/resource contract, then integrate the exact-DP full execution path. DQN full training/evaluation lifecycle remains after exact DP.
