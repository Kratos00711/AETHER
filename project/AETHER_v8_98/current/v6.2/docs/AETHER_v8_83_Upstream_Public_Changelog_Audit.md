# AETHER v8.83 — BBRL upstream public changelog audit

## New source-derived finding

The public `mcastron/BBRL` repository landing page records that its v1.4 changelog fixed an `SBOSSAgent` parser bug: parsing `--delta` had used the `--C` flag instead. The same page lists BFS3, SBOSS and BEB agent additions in v1.3, and later v2.0 additions including a modified FANN 2.2.0 library and ANN-related agents.

This materially strengthens the rationale for a dedicated `--delta` / `--C` regression test. It does **not** verify the v2.0 parser source, its defaults, or a compiled binary. The existing Python sentinel test remains a contract fixture only.

## Evidence boundaries

The page is the mutable `master` landing page, not a commit-pinned source snapshot. Although it lists `CMakeLists.txt` and `LICENSE.md` and displays GPL-2.0 metadata, neither file's exact bytes were retrieved. No C++ implementation file was retrieved, no native build was run, and no native parser conformance was established.

## Consequences

1. Keep the SBOSS `--delta` / `--C` source mapping blocked until the exact release source is inspected.
2. On source arrival, inspect the parser implementation and the history around the v1.4 fix.
3. Test two distinct sentinel values through the compiled upstream CLI, not only through a Python fixture.
4. Pin the source to a full commit SHA and bind all parser/build/license evidence to its source-tree digest.

## Validation

- 228 BBRL-focused tests passed before this addition.
- 8 new public-evidence guard tests added.
- No native build, experiment, confirmatory run, or research-gate promotion.

## Source

- `https://github.com/mcastron/BBRL` — repository landing page and changelog (accessed 2026-12-05).
