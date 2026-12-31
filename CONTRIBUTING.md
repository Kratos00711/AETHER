# Contributing to AETHER

This repository preserves a supplied research archive and provides a maintained publication layer around it. Please start with the [research status](docs/experiments.md), [reproducibility guide](docs/reproducibility.md) and [branch workflow](docs/workflow.md).

## Choose the right branch

- `main`: the stable, reviewed public project and documentation.
- `develop`: integration for future implementation and tooling changes.
- `docs/research-guide`: documentation and visual improvements, reviewed into `main`.
- `release/archive-2026-12-07`: a preserved branch at the original public archive release. It is not an assertion of a new scientific release.

Create short-lived `feature/<topic>`, `fix/<topic>` or `research/<topic>` branches from `develop`. Open a pull request into `develop`; promote a tested integration change into `main` with a separate PR. Documentation-only changes may target `main` directly through a PR. These branch names describe the workflow; they do not authorize new experiments or change archived research gates.

## Preserve the record

Treat `project/`, `archive/FILE_MAP.json`, `archive/RELEASE_PARTS.json`, `archive/SHA256SUMS.txt` and `archive/chunks/` as the preserved archive. Do not rewrite them to make historical results or tests appear cleaner. Keep embedded `_git_history` files intact. Place new research work in a separate, clearly named directory with its own version, environment and study specification.

Retain negative results and distinguish original frozen results, corrected analyses, exploratory pilots and new experiments. Do not merge evidence streams or imply independent reproduction without the corresponding evidence. Changes to research claims must cite exact archived paths, versions and limitations. Existing third-party notices continue to apply; see [rights and third-party materials](docs/third-party.md).

## Before submitting a PR

Use Python 3.11 or newer:

```sh
python -m unittest discover -s tools -p test_archive_tools.py
python tools/check_publication.py
python tools/verify_snapshot.py
```

These checks validate publication tools, links, SVG structure and preservation of the original member bytes. They do not rerun scientific experiments or establish that the archived research test suite passes.

Explain the problem, change, checks and any effect on evidence or provenance in the PR template. Include a rendered screenshot when changing a diagram. Never add credentials, personal chat exports or unrelated local files.

`main` and `develop` use PR and archive-integrity checks. The sole-maintainer setup does not require another person's approval; no independent scientific review is implied by a merge.
