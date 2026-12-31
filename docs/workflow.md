# Branches and contribution workflow

[Repository branches](https://github.com/Kratos00711/aether-research/branches) · [Contribution guide](../CONTRIBUTING.md) · [Actions](https://github.com/Kratos00711/aether-research/actions)

| Branch | Purpose | Normal destination |
|---|---|---|
| `main` | Stable public project and documentation | Published default branch |
| `develop` | Integration of reviewed implementation/tooling work | PR into `main` |
| `docs/research-guide` | Documentation, navigation and visuals | PR into `main` |
| `release/archive-2026-12-07` | Preserved original archive-release commit | Kept fixed; do not merge new work into it |

![Branch workflow](../assets/branch-workflow.svg)

Create short-lived feature and fix branches from `develop`. Rebase or merge the current integration branch into a working branch as needed, then open a PR. Once integration is ready, use a PR from `develop` into `main`. Use documentation PRs directly into `main` for changes that do not need an integration cycle. Refresh the documentation branch from `main` before a new documentation task.

The `archive-2026-12-07` tag and `release/archive-2026-12-07` branch refer to the original archive publication commit. Later workflow and documentation changes on `main` do not change the release assets. The date identifies the supplied archive, not a new validated scientific milestone.

## Checks and branch rules

The **Archive integrity** workflow runs on PRs into `main` and `develop`, pushes to the maintained branches, and manual dispatch. It verifies all mapped archive-member bytes, tests the preservation helpers, and checks publication links and SVG XML. Its job is named **Archive integrity**. Scientific tests and experiments are outside this workflow.

`main` and `develop` require a PR and a successful **Archive integrity** check against the current target branch. Force pushes and deletion are blocked. Review approval count is zero for the sole-maintainer setup. The archive release branch is locked; archive tags are protected against update and deletion. These repository controls do not constitute independent scientific review.

If an actual correction to an archived artifact becomes necessary, retain the original release, create a separately versioned correction with provenance, and explain the relationship explicitly. Do not replace the existing ZIP parts.
