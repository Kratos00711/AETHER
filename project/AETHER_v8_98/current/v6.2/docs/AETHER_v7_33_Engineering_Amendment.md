# AETHER v7.33 — Expanded Launch, Contract, Lifecycle and Evidence Provenance Audit

**Date:** 4 December 2026  
**Active branch:** `current/v6.2/`  
**Parent:** v7.30  
**Batch:** v7.31–v7.33

## v7.31 — Experiment-to-adapter launch inventory

- Added `tools/audit_experiment_launch_paths_v731.py` and `diagnostics/experiment_launch_path_audit_v731.json`.
- Reviewed all 33 top-level experiment scripts and resolved their statically visible local `aether_v6` import graph.
- 23 scripts directly import local AETHER modules; 23 have direct calls to imported symbols; 113 imported-symbol call sites were inventoried.
- Three scripts expose dynamic import/module-loading calls and are explicitly flagged for manual/runtime follow-up.
- No registered comparator family adapter entrypoint was statically reachable from these 33 experiment-script import graphs. This does **not** mean no experiments are present: many scripts call lower-level algorithms, samplers, estimators or policy evaluators directly. It also does not exclude external shell/notebook launchers or dynamic runtime dispatch.
- No experiment script was executed by this audit.

## v7.32 — Completed-record identity and lifecycle phase audit

- Extended `ComparatorEligibilitySpec` with optional condition ID, test-seed block, test-seed manifest digest, software fingerprint and algorithm seed. Existing contracts remain backward compatible; stronger identity checks apply when these fields are declared.
- Extended `audit_contract_record()` to compare each declared identity field against the completed `ResourceRecord`; pairwise contract preflight now rejects condition, test-seed block/manifest and software fingerprint mismatches when either method declares those fields.
- Added completed-record fixtures across Bandit, VOC, BMPS, BAMCP, UCT, Exact-DP and DQN, plus deliberate mismatch cases.
- Added `audit_lifecycle_phase_measurements()`: distinguishes `None` (absent) from numeric `0.0` (measured zero), and positive durations; required phases must be present and valid.
- Added actual development-adapter runtime fixtures for all seven families. Required phase fields were present in the returned records. DQN optional checkpoint logging remains absent when no checkpoint output is requested.
- Added `diagnostics/lifecycle_source_phase_audit_v732.json`. Six families expose required phase names in source; BMPS uses dynamic phase-name dispatch and is therefore explicitly marked as requiring runtime trace evidence. The runtime fixture confirms its required record fields for the tested configuration, not all possible protocol paths.

## v7.33 — Converted-work evidence provenance and environment limits

- Added converted-work schema `aether.converted-work.v2` with explicit reviewer identity and per-method relative evidence artifact paths.
- Added safe-path checks and optional artifact-root existence/SHA-256 verification. Legacy v1 remains accepted for historical compatibility but only provides digest strings; it does not bind an artifact path or reviewer identity.
- Added tests for successful artifact binding, mandatory artifact-root verification at panel level, actual file digest verification, tamper rejection, traversal rejection and missing-artifact rejection.
- Added `diagnostics/execution_environment_capability_v733.json`.
- Current host: Linux x86_64, Python 3.13.5, spawn available; torch is CPU-only (`2.10.0+cpu`), CUDA unavailable. Windows/macOS execution and GPU determinism remain unverified because those environments/devices are unavailable here.

## Validation

- Full integrated suite: **722 passed, 0 failed, 0 skipped, 1 warning**, 132.00 seconds.
- Full run used the repository import configuration (`src`, `tools`, repository root). A plain `pytest` invocation is not valid here: it produces three import-collection errors because `tools`/`experiments` are not on the import path. This is an invocation issue, not test failures.
- Additional new focused coverage: 34 tests relative to v7.30; full suite is the canonical result.
- Python compileall: passed.
- AST parse: 223 Python files, zero errors.
- JSON parse: 1,293 files, zero errors.
- Remaining warning: one existing scikit-learn Gaussian-process convergence warning in `tests/test_bmps_protocol_v616.py::test_protocol_uses_disjoint_train_selection_test_partitions` (noise-level optimum near lower bound).
- No confirmatory experiment, seed allocation, tuning or gate promotion was performed.

## Workspace preservation and release archive

- Compared against the exact v7.30 workspace archive: all **3,863** prior files retained; zero missing.
- **15 new files**, **7 existing files modified**; no unexpected modified paths.
- Historical and source-archive directories are byte-identical to v7.30.
- Current release ZIP: `AETHER_Full_Integrated_Workspace_v7_33_Expanded_Experiment_Contract_Lifecycle_2026-12-04.zip` (3,881 files; approximately 100.8 MB); ZIP integrity passed and all 3,880 non-self-referential manifest hashes verified.
- ZIP SHA-256 is supplied alongside the downloadable release archive.

## Scientific status — unchanged

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

Track B v4 remains frozen. Historical P0–P11, Track A and Track B v1–v4 evidence remain preserved. These engineering checks do not establish algorithmic fidelity, canonical comparator coverage, cost-model validity, external validity or a scientific gate pass.
