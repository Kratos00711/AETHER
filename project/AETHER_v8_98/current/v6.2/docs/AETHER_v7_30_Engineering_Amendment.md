# AETHER v7.30 Engineering Amendment

**Date:** 4 December 2026  
**Scope:** Expanded source audit and cross-family draft-contract gate regression.

## Motivation

The v7.29 RNG inventory was limited to 15 files and used a substring check for the word “confirmatory”. That substring check incorrectly treated negated phrases such as “no confirmatory claims” as positive confirmatory-language signals. The v7.30 work broadens source visibility and fixes that reporting error without changing experiment data or scientific acceptance criteria.

## A. All-experiment source inventory

`tools/audit_rng_experiment_sources_v730.py` scans every top-level `experiments/*.py` file (33 in this workspace). The report stores source hashes, prior RNG inventory membership, classifications, docstring phrase signals, RNG API call names, process-launch surfaces, dynamic execution/import surfaces, file-I/O surfaces, and pipeline-like call names.

The 15 previously inventoried RNG-bearing scripts retain their source classifications. The other 18 scripts are reported as having no listed RNG API detected by this AST scan; this does **not** prove they are deterministic, non-stochastic, offline-only, or unreachable from other code.

## B. Confirmatory-language audit

The phrase audit separates:
- `not_mentioned`;
- `explicitly_not_claimed`;
- `affirmative_language_present`;
- `mixed_or_ambiguous`.

The parser uses sentence-level negation context so line-wrapped docstrings such as “It does not establish ... or authorize confirmatory experiments” are not flagged as affirmative. This is a conservative docstring heuristic, not semantic classification or runtime authorization. The generated report records 14 explicit negations, 19 non-mentions, zero affirmative-language cases, and zero mixed cases.

## C. Cross-family preflight regression

`tests/test_contract_preflight_families_v730.py` exercises the common isolated-family dispatch boundary for bandit, VOC, BMPS, BAMCP, UCT, Exact-DP and DQN. An unfrozen draft contract must reject a confirmatory-stage request before worker creation. A checksum-tamper test verifies post-build edits are detected.

This does not freeze preregistration, allocate seeds, authorize confirmatory execution, or establish scientific comparator fidelity.

## D. Validation and evidence

- New source-audit and contract-gate tests: 12 passed.
- Panel/lifecycle regression: 23 passed.
- Full integrated suite: 688 passed, 0 failed, 0 skipped, one existing scikit-learn convergence warning, 135.90 seconds.
- Compileall: passed.
- Detailed source report: `diagnostics/experiment_source_audit_v730.json`.
- Full-suite log, event journal and final status: `diagnostics/integrated_suite_v730.log`, `diagnostics/integrated_suite_v730_progress.jsonl`, `diagnostics/integrated_suite_v730_status.json`.

## E. Workspace preservation

The v7.29 archive contained 3,850 files. All 3,850 prior files were hash-checked against the v7.30 workspace: zero missing, zero unexplained changes. Four existing workspace/navigation records were intentionally updated. Thirteen new files were added. Full details are in `diagnostics/workspace_preservation_v730.json` and `WORKSPACE_MANIFEST_DELTA_v7_29_to_v7_30.json`.

## F. Scientific interpretation

No new experimental observations, confirmatory seed manifests, benchmark runs, tuning, or human review were added. G0–G6 remain unchanged. Track B v4 remains frozen; Track A negative evidence and P0–P11 historical records remain untouched.

## G. Known limitations and next work

Static analysis cannot fully resolve aliases, runtime-generated imports, reflection, notebooks, shell wrappers, or external orchestration. The next work should trace actual call paths, validate completed ResourceRecord objects against contracts across every family, and audit phase counters at both source and runtime levels. GPU determinism and non-POSIX spawn behavior remain unverified.
