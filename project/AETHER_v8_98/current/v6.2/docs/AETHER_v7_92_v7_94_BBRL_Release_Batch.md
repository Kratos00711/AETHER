# AETHER v7.92–v7.94: BBRL Native Verification Release Batch

## v7.92 — Retry-aware pinned acquisition
Adds bounded retries for transient network errors and selected HTTP statuses, numeric `Retry-After` support, and permanent-error fast failure. It does not claim that acquisition succeeded. The established v7.87 SHA-pinning and v7.86 safe-ingestion path remains the source of truth.

## v7.93 — Evidence bundle consistency
Cross-validates acquisition, ingestion, source audit, build reconnaissance, toolchain preflight, and native admission reports. Requires a full commit SHA and archive digest, checks declared commit identities and compares available source-tree fingerprints. Missing evidence fails closed.

## v7.94 — Guarded native build runner
Adds a plan-only-by-default CMake configure/build/CTest runner. Execution requires both `--execute` and `--allow-source-code-execution`; it uses argv arrays with `shell=False`, bounded timeouts, and stops at the first failed stage. A successful build is not algorithm parity.

## Current evidence boundary
A live v7.92 retry-aware acquisition attempt failed after two requests before an HTTP response because DNS resolution failed. Mocked end-to-end tests verify the SHA-pinned acquisition path. No upstream BBRL source tree, immutable commit SHA, or source archive is present in this release input. Therefore v7.93 must reject the current evidence bundle and v7.94 must remain plan-only. No native build is attempted and no research gate is promoted.
