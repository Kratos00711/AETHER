# AETHER v7.87 — BBRL Commit Pinning and SBOSS Parser Regression Fixture

## Why this checkpoint

The public `mcastron/BBRL` repository page identifies BBRL as a C++ Bayesian-RL library. Its release notes say v1.3 added `BFS3Agent`, `SBOSSAgent`, and `BEBAgent`; v1.4 records that SBOSS `--delta` had incorrectly been parsed using the `--C` flag and that this was fixed. The same page displays the GPL-2.0 license and 104 commits on `master` at the time inspected. These are repository-page observations, not source-code inspection.

GitHub documents that source archives can be requested for a specific commit and that a commit-addressed archive preserves the extracted file contents, unlike a branch-addressed archive. v7.87 therefore adds a downloader that first resolves branch HEAD to a full SHA, then requests the archive by that SHA.

## New implementation

- `src/aether_v6/bayes_rl_bbrl_acquire_v787.py`
  - Queries the GitHub REST commit endpoint for the requested branch.
  - Requires a full 40-character lowercase hexadecimal commit SHA in the response.
  - Requests the ZIP archive using that SHA, not the branch name.
  - Allows redirects only to GitHub API or GitHub codeload hosts.
  - Applies a 200 MiB download limit.
  - Passes the downloaded archive through the v7.86 safe ingestion and SHA-256 inventory code.
  - Writes a separate acquisition manifest recording resolved SHA, API URLs, final archive URL, archive hash and inventory summary.
  - Does not claim semantic parity.
- `tools/acquire_bbrl_source_v787.py`: command-line wrapper. Optional token is read from `GITHUB_TOKEN` (or another named environment variable); no credential is embedded.
- `src/aether_v6/bayes_rl_sboss_cli_regression_v787.py`: minimal specification fixture with independent `--delta` and `--C` arguments.
- `tests/test_bayes_rl_bbrl_acquire_v787.py`: mocked acquisition, SHA validation, redirect allowlist, SBOSS flag-independence and invalid-value tests.

## Important limitation

The SBOSS parser fixture is a regression oracle derived from the v1.4 changelog note. It is not the upstream C++ parser and cannot prove the native parser is fixed. The acquisition code was tested with mocked GitHub responses; live network retrieval was not possible in this execution environment. No commit SHA has been acquired or pinned in this checkpoint, and no C++ source has been built or inspected.

## Usage when network is available

```bash
PYTHONPATH=src python tools/acquire_bbrl_source_v787.py ./external/bbrl_source --branch master
```

Optionally set `GITHUB_TOKEN` to increase GitHub API rate limits. After acquisition, verify `AETHER_BBRL_ACQUISITION_v787.json`, `AETHER_BBRL_SOURCE_INGEST_MANIFEST_v786.json`, the commit SHA and GPL-2.0 notices before native code review. Do not use the current branch name as the source identity in subsequent audits; use the resolved SHA and archive checksum.

## Validation

- Focused v7.86 + v7.87 tests: 12 passed.
- Full `tests/test_bayes_rl*.py`: 70 passed.
- Python compilation and repository-wide AST/JSON checks are recorded in `CURRENT_STATUS_v7_87.md`.
- No confirmatory experiments, tuning, gate promotions or paper drafting were run.

## Native audit still outstanding

1. Obtain the archive and pin the resolved commit SHA.
2. Inspect native BFS3/FSSS, SBOSS, BEB, factories, serialization and timing source.
3. Verify the `--delta`/`--C` parser behavior in the actual C++ CLI.
4. Build with the upstream toolchain and add deterministic native-vs-reference conformance fixtures.
5. Only then reassess baseline parity.
