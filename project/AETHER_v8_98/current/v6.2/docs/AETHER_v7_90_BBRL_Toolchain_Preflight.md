# AETHER v7.90 — BBRL toolchain preflight

## Purpose

Prepare an evidence-backed toolchain inventory for a future native build of a commit-pinned BBRL source snapshot. This checkpoint deliberately does not attempt to compile or execute upstream source because the source archive has not been acquired.

## Implementation

- Probes availability and version output for CMake, C/C++ compilers, Make, Ninja, pkg-config, Git, clang-tidy and cppcheck.
- Optionally checks explicitly named pkg-config packages; it does not guess dependencies from lexical CMake references.
- Can compute a deterministic source-tree digest, excluding VCS metadata and conventional build/cache directories.
- Writes JSON and Markdown provenance reports.
- Fails the minimum readiness check if either CMake or a `c++` compiler is absent or its version probe fails.

## Safety and scope

Only tool `--version` and explicitly requested `pkg-config --modversion` probes execute. No CMake configure, compilation, test binary, network request, or upstream code is run. Tool presence does not establish compiler ABI compatibility, dependency compatibility, or native buildability.

## Validation

Synthetic tests cover available/missing toolchains, source-tree hashing, report generation, and invalid package names. The tool is ready to run against the eventual pinned source snapshot.

## Next step

Acquire BBRL at a full commit SHA; run v7.88 lexical audit, v7.89 build reconnaissance and this preflight against the same immutable tree; then manually review dependency findings before any configure/build attempt.
