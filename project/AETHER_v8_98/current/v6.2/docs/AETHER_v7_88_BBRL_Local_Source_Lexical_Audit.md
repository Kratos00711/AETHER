# AETHER v7.88 — BBRL local-source lexical audit

## Purpose

v7.88 adds an offline audit utility for the pinned BBRL source snapshot once it is available locally. It creates a SHA-256 inventory of C/C++ source files and hash-anchored line evidence for BFS3, SBOSS, BEB and offline-related class/struct declarations, `--delta` / `--C` option occurrences, CMake target declarations, and license-like files.

## Added implementation

- `src/aether_v6/bayes_rl_bbrl_source_audit_v788.py`
- `tools/audit_bbrl_source_v788.py`
- `tests/test_bayes_rl_bbrl_source_audit_v788.py`
- `diagnostics/bbrl_source_lexical_audit_v788.json`

Run against an extracted local source checkout/archive:

```bash
PYTHONPATH=src python tools/audit_bbrl_source_v788.py ./external/bbrl_source --output ./diagnostics/bbrl_native_audit
```

Outputs:

- `AETHER_BBRL_SOURCE_LEXICAL_AUDIT_v788.json`
- `AETHER_BBRL_SOURCE_LEXICAL_AUDIT_v788.md`

## Interpretation boundary

This is a lexical navigation aid, not a C++ parser. It does not establish that a symbol hit is the active implementation, that a CLI occurrence is wired to the intended parser field, that the code compiles, or that any algorithm matches a canonical paper/reference implementation. C++ macros, templates, overloads, generated code, and build configuration semantics require manual review and native build/conformance tests. The tool deliberately records `claims_native_parity: false`.

## Source availability at v7.88

The original upstream source was not successfully retrieved in this environment because GitHub name resolution failed during the prior acquisition attempt. Accordingly, the utility was validated with synthetic C++ fixtures only. It has not yet produced a report from the actual upstream BBRL repository. The v7.87 commit-pinning downloader remains the intended acquisition path; no commit SHA or native parser verification is claimed here.

## Validation

- New lexical-audit tests: 2 passed.
- v7.87 acquisition / SBOSS parser-fixture tests: 6 passed.
- Combined focused run: 8 passed.
- No upstream C++ build, semantic audit, or native parity test was possible.
