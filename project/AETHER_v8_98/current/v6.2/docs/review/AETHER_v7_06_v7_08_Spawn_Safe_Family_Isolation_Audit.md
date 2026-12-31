# AETHER v7.06–v7.08 — Spawn-Safe Family Isolation and Comparator Audit

**Date:** 4 December 2026  
**Base:** v7.05  
**Active branch:** `current/v6.2`

## v7.06 — Spawn-safe import-path worker

Added `src/aether_v6/isolated_family_runner_v706.py`.

- Resolves module-level adapter functions by `(module, qualified_name)` inside a fresh `multiprocessing` `spawn` worker.
- Accepts only picklable positional/keyword arguments; rejects local/nested callable targets by design.
- Uses the existing `ProcessTreeSampler` and records sampled CPU/RSS/GPU method provenance.
- Validates returned `ResourceRecord` against algorithm seed, test-seed manifest and evaluation-world manifest from `ExecutionContext`.
- Fails closed on worker exceptions and timeouts; does not emit a completed resource record for incomplete work.
- Registry exposes import-path entry points for bandit, VOC, BMPS, BAMCP, UCT, Exact DP and DQN adapters.

This is an opt-in execution dispatcher. It does not automatically rewrite existing launchers or assert that all seven families have completed spawn-isolated parity validation.

## v7.07 — Family migration/parity fixtures

- Added a single family-dispatch API, `run_isolated_family_adapter`.
- Verified direct-vs-spawn-isolated output and native-counter parity for the Bayesian bandit episode adapter.
- Verified direct-vs-spawn-isolated output, native unit/count and DP-state parity for Exact DP.
- Verified registry completeness for all seven currently integrated comparator families.
- Existing fork-based whole-adapter wrapper remains available for legacy closures, but is not the preferred path for threaded/GPU processes.

**Migration boundary:** VOC, BMPS, BAMCP, UCT and DQN are registered but do not yet have direct-vs-spawn-isolated execution parity fixtures in this checkpoint. DQN agent serialization/device semantics require separate verification before GPU use. Registry presence is not equivalent to validated migration.

## v7.08 — regression and audit

Selected combined tests:

- Spawn family runner, existing isolated comparator and lifecycle tests.
- Bandit, VOC, search, BMPS and advanced-baseline pipeline tests.
- Common comparator assembly and resource sampling tests.

Result: **87 passed** in 18.86 seconds. Three expected Python 3.13 `fork()` multithreaded-process deprecation warnings came from the legacy fork-wrapper tests. The new spawn tests passed without those warnings.

Additional checks:

- Python compilation: passed.
- AST parse: passed (181 Python files, zero syntax errors).
- JSON parse: passed (1,268 JSON files, zero parse errors).
- Full test suite: not run to completion; v7.05 full-suite timeout remains unresolved.

## Known limitations / no overclaim

1. `spawn` requires picklable inputs; complex in-memory objects such as DQN agents may need explicit state/spec serialization.
2. GPU execution, CUDA context initialization, cross-device determinism and GPU memory sampling are not validated by the CPU fixtures.
3. The process-tree sampler is sampled, not kernel-exact; short-lived descendants can be missed.
4. Only bandit and Exact DP have direct-vs-spawn parity tests in this checkpoint. Other registered families remain pending individual parity fixtures.
5. This checkpoint contains no benchmark-scale, confirmatory, or publication-confirmatory experiments and no tuning campaign.
6. G0–G6 are unchanged.

## Next work

- Add family-specific parity fixtures for VOC, BMPS, BAMCP, UCT and CPU DQN.
- Design an explicit serialized DQN worker specification rather than attempting to pickle live CUDA state.
- Diagnose the previously slow full-suite partitions using per-module timings and deterministic partitions.
- Only after these checks, define a matched isolated resource protocol for all comparator families.


Spawn startup/pickling failures now close both pipe endpoints and the sampler before propagating the error; targeted spawn/legacy-isolation regression after this hardening: 11 passed (three legacy-fork deprecation warnings).
