# AETHER v8.09–v8.12 — BBRL source recovery and native-conformance readiness

Date: 2026-12-05  
Active line: `current/v6.2`  
Parent: v8.08

## Executive outcome

This four-version batch strengthens the route from public repository metadata to a safely pinned upstream source snapshot and then to native conformance. The acquisition was attempted against multiple approved GitHub endpoints, but this runtime still could not resolve `api.github.com` or `github.com`. No source bytes, immutable commit SHA, archive digest, or C++ tree fingerprint were obtained. The later audit and conformance stages therefore remain explicitly blocked; only synthetic contract fixtures were executed.

## v8.09 — Multi-endpoint, immutable-SHA source acquisition

Added `bayes_rl_bbrl_acquire_v809.py` and `tools/acquire_bbrl_source_v809.py`.

- Resolves a full 40-character commit SHA from GitHub REST commit metadata, with the GitHub Atom commit feed as an independent metadata fallback.
- Once resolved, every archive fallback uses that exact SHA: GitHub REST zipball, GitHub commit archive, then codeload commit ZIP.
- Restricts HTTPS hosts to `api.github.com`, `github.com`, and `codeload.github.com`; redirect targets are checked before following.
- Bounds metadata/archive response sizes, retries transient HTTP/network failures, and delegates extraction to the existing v7.86 safe-ingestion routine.
- Does not build or execute upstream code.

**Live outcome:** failed before commit resolution because DNS resolution failed for both REST and Atom endpoints. See `diagnostics/bbrl_source_acquisition_attempt_v809.json`. This is not an upstream repository outage finding; it is a runtime network-resolution failure.

## v8.10 — License, source inventory and CMake reconnaissance

Added `bayes_rl_bbrl_source_license_audit_v810.py` and `tools/audit_bbrl_source_v810.py`.

The audit inventories C/C++ files, searches for the three agent class declarations, hashes license files, and lexically extracts CMake executable/library declarations, link statements and subdirectories. It records a GPL-2.0 obligations checklist for review (notice preservation, corresponding-source obligations where applicable, modification marking, warranty disclaimer retention, and dependency-license review).

The current diagnostic is `no_source_snapshot`; therefore the exact `LICENSE.md`, actual class declarations and real CMake target graph remain uninspected. The public repository page labels the project GPL-2.0, but that label is not treated as a complete legal review. No legal-compliance conclusion is made.

## v8.11 — Native protocol admission and SBOSS parser regression contract

Added `bayes_rl_bbrl_native_conformance_v811.py` and `tools/build_bbrl_native_conformance_plan_v811.py`.

- Produces a blocked-by-default conformance plan requiring a commit-pinned source snapshot, exact license text, CMake graph, agent class locations, and source-line evidence for SBOSS `--delta` and `--C`.
- Adds a sentinel contract test that detects cross-wiring of the two SBOSS values.
- CLI argv construction requires an explicit audited option map and verified-source acknowledgement.

**Important:** the sentinel test is a synthetic contract test only. It does not test the upstream C++ parser. The plan remains `blocked`, and no native command is executed.

## v8.12 — Differential fixture pack and evaluator

Added `bayes_rl_bbrl_differential_fixtures_v812.py` and `tools/build_bbrl_differential_fixture_pack_v812.py`.

- Builds a deterministic, two-state/two-action tabular fixture pack for BEB-KN, SBOSS and BFS3/FSSS.
- Wraps the fixtures in the existing v8.01 request envelope.
- Evaluates supplied reference/native records using the existing v7.97 metric comparator and v8.02 semantic checks, with an additional exact selected-action check.
- Every output is labelled `fixture_only`; the pack does not invoke an upstream binary or establish parity.

Fixture digest: `3ccf8dec78d420f7bbf2c5884682171baadf960d6d48c84fe72f64dba857e14b`.

## Validation

- New tests: **16 passed** across four component test modules plus one end-to-end integration test.
- The tests exercise mocked endpoint fallback, immutable-SHA reuse, malformed SHA rejection, synthetic license/CMake inventory, blocked native admission, SBOSS sentinel separation, and differential fixture validation.
- The synthetic fixture test does not constitute upstream source evidence.
- No C++ configure/build/CTest run occurred.
- No native binary was executed.
- No algorithm-parity or benchmark-performance result was produced.
- Focused Bayesian-RL selection (`tests/test_bayes_rl*.py`): **220 passed in 6.33s**. The full repository suite was not run in this batch.

## External source facts observed

The public BBRL repository page identifies the project as a C++ Bayesian-RL benchmark library, shows `master`, 104 commits, `src/`, `scripts/`, `doc/`, `data/distributions/`, `templates/`, top-level `CMakeLists.txt`, and a GPL-2.0 license label. Its changelog says v1.3 added `BFS3Agent`, `SBOSSAgent`, and `BEBAgent`; v1.4 fixed the SBOSS `--delta`/`--C` parsing bug and an experiment elapsed-time measurement bug. The rendered repository page is metadata/changelog evidence only; source-tree pages and raw file endpoints remained inaccessible.

References:
- https://github.com/mcastron/BBRL
- https://doi.org/10.1371/journal.pone.0157088
- GitHub source archive stability guidance: https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives

## Research gates — unchanged

| Gate | Status |
|---|---|
| G0 | OPEN |
| G1 | NOT PASSED |
| G2 | OPEN / INCOMPLETE |
| G3 | OPEN / NOT DEMONSTRATED |
| G4 | OPEN / NOT PASSED |
| G5 | OPEN / INCOMPLETE |
| G6 | NOT FROZEN |

No confirmatory experiments, tuning campaigns, gate promotions, or paper claims are authorized or performed by this batch.
