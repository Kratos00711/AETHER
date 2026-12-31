# AETHER current status — v7.90

**Active development line:** `current/v6.2`  
**Checkpoint:** v7.90 — BBRL toolchain preflight  
**Parent:** v7.89 — BBRL build-system reconnaissance

## Implemented

1. Added non-invasive probes for CMake, C/C++ compilers, Make, Ninja, pkg-config, Git, clang-tidy and cppcheck.
2. Added optional explicit pkg-config package version checks.
3. Added deterministic source-tree digest with documented exclusions.
4. Added JSON/Markdown reports and CLI wrapper.
5. Added tests for ready/missing toolchain, source digest, report output and invalid package names.

## Validation

- Bayesian-RL test group: **77 passed**.
- Combined v7.86–v7.90 focused BBRL tests: **19 passed**.
- `compileall`: passed.
- Python AST: **338 files, 0 errors**.
- JSON: **1,344 files, 0 errors**.
- Full repository pytest was attempted but exceeded the 120-second execution limit at approximately 54% progress; no failure had been reported before timeout. It is not recorded as a pass.
- Current environment preflight: CMake 3.31.6, GCC/G++ 14.2.0, Clang 17.0.0, Make 4.4.1, Ninja 1.12.1, pkg-config 1.8.1 and Git 2.47.3 detected. `clang-tidy` and `cppcheck` were not detected.
- Minimum CMake/compiler readiness check: passed.

## Source acquisition status

The commit-pinned BBRL archive remains unavailable in the current network environment. No source snapshot was supplied to the preflight; no CMake configure, native build or source tests were run.

## Governance

No native parser fix, canonical algorithm fidelity, buildability, native parity, experimental result or manuscript claim is asserted. Research gates remain unchanged. Historical/frozen materials remain preserved.
