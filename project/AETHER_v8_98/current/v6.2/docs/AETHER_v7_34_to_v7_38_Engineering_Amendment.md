# AETHER v7.34–v7.38 Engineering Amendment

**Active development branch:** `current/v6.2`  
**Parent checkpoint:** v7.33  
**Release checkpoint:** v7.38  
**Scope:** execution observability, contract boundaries, launch discovery, evidence provenance, and validation infrastructure.

## v7.34 — Persisted phase-event traces

- Added `PhaseEvent` records with invocation index, phase name, monotonic start/end offsets, duration, status, clock name/resolution, current-process CPU time, process ID, exception type, and measurement scope.
- `PipelineRecorder` retains completed and failed invocation events; successful assembled pipelines carry the ordered event trace and digest.
- The aggregate `ResourceRecord` now carries canonical phase-event JSON and SHA-256. `ResourceRecord.validate()` checks schema shape, sequential invocation indices, allowed phases/statuses, finite positive intervals, non-overlap/order, clock provenance, process identity, CPU values and digest integrity.
- The worker-result envelope already checksums the serialized `ResourceRecord`, so the trace is protected across spawn serialization without a second, inconsistent trace transport.
- BMPS dynamic `phase_runner` invocations retain repeated tuning/training events rather than collapsing repeated stages into one label.
- Failed `PipelineRecorder` invocations remain available through the recorder's in-memory `phase_events`; they are not emitted as successful aggregate records.

**Boundary:** event presence does not prove that the timed callback encloses every relevant operation, and process CPU remains current-process CPU unless a separate process-tree sampler is used.

## v7.35 — Direct and spawn contract boundaries

- `run_validated_direct_adapter` accepts an optional draft evaluation contract and method ID; preflight runs before invoking the adapter, and completed records are audited after return.
- `run_spawn_isolated_adapter` accepts an optional contract, method ID and stage; preflight occurs before worker creation, and the deserialized record is audited in the parent before outer resource fields are updated.
- `run_isolated_family_adapter` passes contract identity through the spawn boundary and retains its post-return audit.
- Confirmatory-stage requests remain rejected because the contract is explicitly `draft_not_frozen`.
- Added deliberate direct-boundary mismatch and pre-execution rejection tests.

**Boundary:** these wrappers protect calls made through them; they do not force every arbitrary caller in the repository to use a validated wrapper.

## v7.36 — Whole-workspace launch-surface inventory

- Added a static inventory for shell scripts, notebooks, workflow/task YAML, INI/TOML build configuration, Makefiles and Dockerfiles.
- Scanned 95 non-Python launch/configuration surfaces across the workspace, including historical source snapshots; 27 files contained candidate launch signals.
- No notebooks were present in the scanned workspace.
- Manually reviewed the three dynamic-import surfaces previously identified in experiment scripts:
  1. `frozen_policy_transfer_v629.py` uses a literal `__import__` target for `aether_v6.frozen_policy`.
  2. `uct_disagreement_predictive_value_v648.py` loads the v6.47 audit helper by a local file path and performs grouped-CV/cluster-bootstrap reanalysis of saved v6.44-derived data; its source states that no new UCT searches are run.
  3. `uct_realized_return_external_outcome_v649.py` loads the same helper and draws fresh development evaluation streams over reused v6.44 worlds/frozen policies; it is not an independent world replication or confirmatory evaluation.
- Source hashes and review notes are in `diagnostics/dynamic_import_manual_review_v736.json`.

**Boundary:** text matches are discovery signals, not proof of execution. Remote schedulers, generated code, unavailable external workflows and ignored files may remain undiscovered. No script was executed by this audit.

## v7.37 — Content-addressed evidence manifest

- Added deterministic `aether.workspace-artifact-manifest.v1` builder/verifier.
- Added converted-work v3 validation: reviewer identity, artifact manifest path/digest, exact evidence path membership, per-file SHA-256 and size verification, safe relative paths, and panel roster/arithmetic checks.
- Converted-work v1/v2 remain readable under their earlier validation rules; v3 is additive.
- `diagnostics/WORKSPACE_ENGINEERING_EVIDENCE_MANIFEST_v737.json` indexes five engineering audit outputs. This is an engineering-evidence index, **not** calibration evidence for heterogeneous native-work conversion.
- Added fixture tests for valid manifests, path traversal, duplicate paths, missing/tampered artifacts, and v3 panel validation.

**Boundary:** reviewer fields and review declarations are not proof of reviewer independence. No actual independently reviewed scientific calibration artifact was created in this batch.

## v7.38 — CI and validation infrastructure

- Added `pytest.ini` with `pythonpath = src tools`; this fixes the earlier test collection error for test modules importing audit utilities from `tools/`.
- Updated the shell test entrypoints to rely on the shared pytest configuration.
- Added a root-level GitHub Actions matrix for Ubuntu, macOS and Windows across Python 3.11, 3.12 and 3.13 (nine configured jobs).
- The CI matrix is configured but has not been executed from this local environment.
- Current local environment: Linux x86_64, Python 3.13.5, CPU-only PyTorch. Windows/macOS, alternate Python versions and CUDA/GPU determinism remain unverified.

## Validation record

The repository collected **730 tests**. All 730 passed in partitioned execution:

- 621 ordinary tests across four test-module groups.
- 108 process/spawn-sensitive tests across fresh-process module runs.
- 1 preserved Track B v4 claim-audit test.
- 0 failures and 0 skips; one existing scikit-learn Gaussian-process convergence warning.

A single-process full-suite attempt did not complete in this environment: it repeatedly stalled during later spawn-isolation tests after earlier numerical tests. The partitioned run is therefore the verified complete test coverage; it must not be described as one uninterrupted pytest process passing.

Additional checks: Python compilation passed; AST parsing passed for 231 Python files; JSON parsing passed for 1,297 JSON files before final packaging; the final package integrity and preservation audit are recorded in the release status.

## Scientific and historical boundaries

- No confirmatory experiments, confirmatory seed allocation, tuning campaigns or gate promotions were performed.
- G0–G6 remain at their v7.33 statuses.
- Track B v4 remains frozen and immutable; Track A negative-results evidence and P0–P11 historical materials remain preserved.
- Passing engineering tests do not demonstrate algorithmic superiority, canonical baseline fidelity, external generalization or gate completion.
- Paper drafting remains deferred.
