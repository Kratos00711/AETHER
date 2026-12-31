# AETHER v7.87 — Current Status

- Active development branch: `current/v6.2`
- Parent checkpoint: v7.86
- New checkpoint: v7.87 — commit-pinned upstream acquisition helper + SBOSS parser regression fixture.

## Implemented

1. Added GitHub API acquisition helper: resolves branch HEAD to a full 40-character SHA, then requests a SHA-addressed source archive.
2. Added redirect host allowlist, 200 MiB cap, archive SHA-256 and integration with v7.86 safe archive ingestion.
3. Added an independent parser regression fixture ensuring `--delta` and `--C` are distinct inputs. This is based on the upstream v1.4 release note, not native parser source.
4. Added tests for mocked commit resolution, SHA validation, redirect rejection, flag independence and invalid values.

## Validation

- Focused source-ingest + v7.87 tests: 12 passed.
- Full Bayesian-RL test group: 70 passed.
- `compileall`, full-tree AST and JSON checks: see final checkpoint validation report.
- Full repository test suite not run.

## Upstream source status

The public repository page and release history are visible. Live GitHub API/codeload retrieval remains blocked by DNS in this environment. No immutable SHA is yet pinned, no upstream source files have been inspected, and no native build or parity verification has occurred.

## Research gates (unchanged)

- G0: OPEN
- G1: NOT PASSED
- G2: OPEN / INCOMPLETE
- G3: OPEN / NOT DEMONSTRATED
- G4: OPEN / NOT PASSED
- G5: OPEN / INCOMPLETE
- G6: NOT FROZEN

No confirmatory experiments, N=500 reproduction, tuning campaign, gate promotion or paper drafting performed.
