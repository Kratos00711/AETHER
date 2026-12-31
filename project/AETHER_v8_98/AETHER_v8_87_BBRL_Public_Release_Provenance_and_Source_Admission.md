# AETHER v8.87 — BBRL public release provenance and source-admission audit

## Scope

This batch adds a bounded evidence record from the public `mcastron/BBRL` GitHub repository landing page. It does not pretend that repository metadata is equivalent to a pinned source archive. The inspected page identifies BBRL as a C++ Bayesian-RL benchmark library, displays the `master` branch and 104 commits, exposes `src/`, `scripts/`, `doc/`, `data/distributions/`, `templates/`, `CMakeLists.txt`, `LICENSE.md`, and `README.md`, and labels the repository GPL-2.0. The page lists BBRL 2.0 as the latest release dated 2016-02-18. [Public repository page](https://github.com/mcastron/BBRL)

## Release/changelog facts visible on the repository page

- v1.3 added `BFS3Agent`, `SBOSSAgent`, and `BEBAgent`.
- v1.4 records a fix for an SBOSS parser defect: `--delta` had been parsed using the `--C` flag.
- v2.0 lists a modified FANN 2.2.0 component, EAgent/ANNAgent and ANNAgentFactory, plus additional export and CLI options.
- The repository page links a 2.0 release but the retrieved rendering does not expose the full immutable commit SHA. The source archive bytes were not retrieved.

**Important interpretation:** the v1.4 changelog is historical evidence of a parser bug and its claimed fix in that release. It does not establish that the exact 2.0 source currently linked by the release has correct `--delta` parsing. The regression remains mandatory: supply distinct `--delta` and `--C` values and inspect the resulting stored values independently.

## Supplement recovery status

The article exposes S1 (algorithm pseudocode), S2 (MDP distributions), and S3 (paired sampled Z-test) as supporting-information PDFs. The DOI URLs and publisher file endpoints were attempted through web access; direct retrieval failed. Runtime `curl` attempts also failed before HTTP because DNS resolution was unavailable for DOI, PLOS and GitHub hosts. Therefore:

- S1/S2/S3 PDF bytes: not retrieved;
- exact S2 FDM vectors and reward arrays: not verified;
- S3 statistic, variance estimator, assumptions and tie/equivalence details: not verified;
- SBOSS δ separator between `1e-3` and `1e-4`: remains ambiguous in extracted article text;
- BBRL 2.0 full commit SHA, archive checksum and exact license bytes: not obtained.

## Source admission decision

**Admission remains blocked.** Do not build or claim parity. Required before native execution:

1. Obtain the 2.0 tag target's full commit SHA (40 hexadecimal characters) from Git metadata/API or a verified tag object.
2. Retrieve the archive by immutable commit SHA; hash the archive and every extracted file.
3. Inspect exact `LICENSE.md` bytes and record SPDX/license evidence.
4. Inspect SBOSS parser registration, defaults and independent storage for `--delta` and `--C`.
5. Reconstruct the CMake target/dependency graph from actual files, not landing-page names.
6. Build in an isolated directory and run parser sentinel cases before algorithm differential tests.
7. Retrieve S1/S2/S3 and hash original PDF bytes before transcribing pseudocode, FDM parameters or statistical details.

## AETHER protocol boundary

The BBRL historical protocol remains retrospective: one trajectory per sampled MDP, no explicit compute budget passed into the agent, and computation-time constraints applied a posteriori. AETHER's prospective matched information/computation/wall-clock protocol remains separate. This batch runs no confirmatory experiments, no parameter sweep, and no gate promotion.

## Validation

- New v8.87 provenance validator: 8 focused tests passed.
- New record asserts no full SHA pin, no source archive retrieval, no v2.0 parser verification, and zero supplement PDFs retrieved.
- Full repository test suite not run.

## External evidence

- [BBRL public repository and release/changelog page](https://github.com/mcastron/BBRL)
- [PLOS ONE article and supporting-information index](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0157088)
