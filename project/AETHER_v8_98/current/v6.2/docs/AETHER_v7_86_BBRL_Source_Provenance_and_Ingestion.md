# AETHER v7.86 — BBRL Source Provenance and Ingestion

## Objective

Prepare a safe, reproducible path from the public upstream BBRL repository to a locally pinned native-source audit without pretending that repository metadata is equivalent to source-code inspection.

## Public-source observations

The public repository page identifies `mcastron/BBRL` as a C++ Bayesian-RL library and displays 104 commits on the `master` branch when inspected. Its release notes state that v1.3 added `BFS3Agent`, `SBOSSAgent`, and `BEBAgent`. The v1.4 notes document an SBOSS parsing bug: `--delta` was parsed using the `--C` flag. The page identifies the GPL-2.0 license and describes a v2.0 release. These are repository-page observations, not a pinned checkout or source-level findings.

## v7.86 implementation

- `src/aether_v6/bayes_rl_bbrl_source_ingest_v786.py` accepts a local ZIP or TAR/TAR.GZ archive.
- An immutable 40-character commit SHA is mandatory. Branch names and tags are not accepted as commit identities.
- Archive paths are validated; parent traversal, absolute paths, drive-qualified paths, symlinks, and non-regular TAR entries are rejected.
- The utility computes the archive SHA-256 and per-file SHA-256 values, inventories C/C++ source files, and searches for the three upstream agent class-name symbols.
- It writes `AETHER_BBRL_SOURCE_INGEST_MANIFEST_v786.json` into the extraction directory.
- `tools/ingest_bbrl_source_v786.py` is the command-line entry point.

The helper does not download source, infer a commit SHA, certify source authenticity, compile BBRL, or establish algorithm parity. The user must supply an upstream archive and independently verified full commit SHA. A successful symbol scan is only source discovery, not semantic conformance.

## Native audit checklist once source is available

1. Pin the full commit SHA and archive SHA-256; retain the upstream license and notices.
2. Locate `BFS3Agent`, `SBOSSAgent`, and `BEBAgent` implementation and factory/serialization classes.
3. Trace BFS3 model sampling, root transition sampling, FSSS tree scope, bounds initialization, backups, node selection, and stopping conditions.
4. Trace SBOSS variance/uncertainty calculation, sample count rounding, merged transition/reward construction, resampling trigger, action projection, and `--delta` parsing. Explicitly test the historical v1.4 `--delta`/`--C` regression.
5. Trace BEB count indexing (state-action vs transition), zero-count/prior semantics, bonus placement, and mean-MDP construction.
6. Trace offline learning, serialized artifact format, load/init lifecycle, and time accounting.
7. Build with the documented toolchain and create small deterministic conformance fixtures before any benchmark-scale run.

## Current disposition

The upstream repository is identified and public release-history details are visible, but source archive retrieval failed in this environment. No exact commit SHA is pinned, no native C++ files have been inspected, no native build has been run, and no parity claim is made. Existing Python ports remain independent reference implementations.
