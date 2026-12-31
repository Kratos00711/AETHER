# AETHER v8.91 — BBRL Source Intake & Native Build Audit

Date: 2026-12-05  
Active development line: `current/v6.2`  
Parent checkpoint: v8.90  
Status: source archive received and inspected; immutable release identity and S1–S3 supplements remain open.

## 1. Received artifacts and integrity

| Uploaded artifact | Identification | SHA-256 | Finding |
|---|---|---|---|
| `BBRL-master.zip` | BBRL source archive, 349 ZIP entries | `88b0365eb6fe6e49bf8070a107eea03dc663bc62778a2725d9ad8b3fbe5016af` | ZIP integrity passes; source tree extracted and preserved |
| `file.pdf` | Castronovo et al., *Benchmarking for Bayesian Reinforcement Learning*, PLOS ONE 11(6), e0157088 (2016), 25 pages | `487027450e1406d76aebbc1af87010399ff5e221e7a31bfd604525241d85c2b5` | Identified as main article, not a supplement |
| `file (1).pdf` | Same 25-page article | `487027450e1406d76aebbc1af87010399ff5e221e7a31bfd604525241d85c2b5` | Byte-identical duplicate of `file.pdf` |

The archive README describes BBRL as a C++ library and includes a `2.0` release-history section. However, the uploaded ZIP contains no `.git` directory or commit metadata. Therefore, it is admitted as **received source bytes for inspection**, but not yet as a cryptographically linked copy of the previously identified release commit `5bc9913f022973dee8b5890fbae15edb900fdb0f`.

## 2. Source-level parser findings

Inspected `src/DDS/src/Agent/Agent.cpp`:

- BFS3 parser reads `--K`, then `--C`, and optionally `--D` before constructing `BFS3Agent(K, C, D)` (fallback `BFS3Agent(K, C)`).
- SBOSS parser reads `--epsilon` and `--delta` before constructing `SBOSSAgent(epsilon, delta)`.
- The source therefore supports distinct BFS3 `--C` and SBOSS `--delta` handling. This matches the README's historical note that a SBOSS `--delta`/`--C` parsing bug was fixed in version 1.4; the uploaded source contains the corrected parser path.

The command-line manual independently lists BFS3 parameters `--K --C [--D]` and SBOSS parameters `--epsilon --delta`.

## 3. Native build reproduction

Environment: GCC/G++ 14.2.0, CMake 3.31.6, system ZLIB 1.3.1.

- CMake configure on the preserved source succeeds.
- Unmodified build fails under the toolchain's default C++17 mode because the legacy code uses dynamic exception specifications (`throw(Type)`), removed in C++17.
- The repository's top-level CMakeLists forcibly sets `CMAKE_CXX_FLAGS` to `-g -O3`, overriding a command-line attempt to pass `-std=gnu++11`.
- A disposable build copy (outside the preserved evidence tree) was configured with only the CMake compiler flag amended to append `-std=gnu++11`. No BBRL source files were changed.
- With that compatibility-only build shim, all configured targets compiled and linked successfully: `BBRL-DDS`, `BBRL-custom`, and `BBRL-export` (plus their libraries). Build exit code 0.
- Compiler warnings remain, including deprecated dynamic exception specifications and a pair of `-Wreturn-type` warnings in `src/Xport/src/xport.h`.

Interpretation: **legacy native compilation reproduced with a documented C++11 compatibility shim**. This is not a clean unmodified modern-toolchain build, nor a full reproduction of the paper's benchmark results. Runtime smoke checks are limited: `BBRL-DDS` with no mode reports “No mode selected”; `BBRL-export` with no arguments attempts its export workflow and is not a valid no-op smoke test.

## 4. Evidence admission state

| Gate | State | Reason |
|---|---|---|
| Uploaded source archive integrity | PASS | ZIP CRC test succeeds; archive SHA-256 recorded |
| Source tree inspection | PASS | 349 entries; C++ parser, manuals, scripts and benchmark data inspected |
| Parser cross-check (`--C` vs `--delta`) | PASS | Source implementation and CLI manual agree |
| Native compilation | PASS WITH SHIM | Requires `-std=gnu++11` in disposable build configuration |
| Exact archive-to-release commit identity | OPEN | ZIP has no Git metadata; release-linked SHA not proven by archive itself |
| Official S1 supplement | MISSING | Neither uploaded PDF is S1 |
| Official S2 supplement | MISSING | Neither uploaded PDF is S2 |
| Official S3 supplement | MISSING | Neither uploaded PDF is S3 |
| Full empirical benchmark reproduction | NOT RUN | Supplementary protocol and exact immutable release identity still incomplete |

## 5. Preservation and next work

Original uploaded source ZIP and one canonical copy of the article are preserved under `external_evidence/BBRL/`. The duplicate PDF's identical hash is recorded above; it is not redundantly stored. The source tree is retained as extracted evidence. No historical AETHER evidence was intentionally rewritten.

Next: obtain official S1–S3 files; resolve archive identity against the release-linked commit; audit the exact experiment scripts, FDM sampling, seeds, run counts, timeout and statistical aggregation against supplements; then build a controlled native execution harness and compare outputs before any native-parity claim.
