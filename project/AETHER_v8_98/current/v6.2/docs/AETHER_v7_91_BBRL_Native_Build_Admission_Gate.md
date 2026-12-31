# AETHER v7.91 — BBRL Native Build Admission Gate

## Purpose

v7.91 joins the source lexical audit (v7.88), build reconnaissance (v7.89), and toolchain preflight (v7.90) into one fail-closed admission decision. It prevents a native configure/build attempt from being planned against mismatched, unpinned, or unaudited source.

## Admission requirements

1. Full 40-character upstream commit SHA and verified source-archive SHA-256.
2. Actual upstream source acquired; v7.88 audit executed on that source.
3. v7.89 acquisition/build reconnaissance reports successful acquisition and the same commit.
4. v7.90 toolchain preflight is ready and fingerprints the same source tree.
5. Current source-tree fingerprint matches the preflight (and reconnaissance fingerprint when supplied).
6. Human attestations that license, CMake commands, dependencies, and build targets have been reviewed.

## Safety and scope

The utility only reads reports and source files, computes a deterministic tree fingerprint, and emits a proposed command plan. It does **not** execute CMake, compiler commands, CTest, or source-controlled scripts. Admission means eligible for a separate manual configure review; it does not mean the project builds. Buildability and algorithm parity remain unestablished until a real build and method-specific tests pass.

## Current outcome

The available v7.88/v7.89 reports say upstream source acquisition failed before a commit SHA was obtained. The v7.90 report has no source snapshot. Therefore the current evidence must fail closed. This is the correct outcome, not a software failure.

## CLI

```bash
PYTHONPATH=src python tools/admit_bbrl_native_build_v791.py \
  --source-root external/bbrl_source \
  --audit-report diagnostics/bbrl_source_lexical_audit_v788.json \
  --build-report diagnostics/bbrl_build_recon_v789.json \
  --preflight-report diagnostics/bbrl_toolchain_preflight_v790/AETHER_BBRL_TOOLCHAIN_PREFLIGHT_v790.json \
  --commit-sha <40-char-sha> --archive-sha256 <64-char-sha> \
  --license-reviewed --cmake-commands-reviewed --dependencies-reviewed --targets-reviewed \
  --output diagnostics/bbrl_native_admission_v791.json
```

The current workspace intentionally does not supply placeholder SHA values or attestations.
