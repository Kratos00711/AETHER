# AETHER continuation state — v8.85

Continue from the complete v8.85 workspace ZIP. Active branch remains `current/v6.2`. Preserve all prior historical/frozen evidence byte-for-byte.

## What v8.85 adds
- Consolidated BBRL release identity and immutable-source admission contract.
- Explicit retrieval ledger for GitHub tag API, tag archive, PLOS S2, and PLOS S3; all four runtime requests failed before HTTP due temporary DNS resolution failure.
- A detailed historical BBRL vs prospective AETHER protocol crosswalk.
- SBOSS `--delta`/`--C` parser source-inspection checklist and three distinct-value native sentinel cases.
- Fail-closed Python validators and 22 focused tests.

## Current evidence limits
- BBRL 2.0 tag and abbreviated commit `5bc9913` are metadata only; full SHA not resolved.
- No commit-pinned archive bytes, source-tree manifest, parser source, CMake graph, or exact license bytes.
- S2/S3 labels/titles are known from article metadata; PDF bytes and content are not obtained.
- Native parser sentinel tests are specified but not executed.
- Source admission helper validates metadata shape only; it does not authenticate source bytes.

## Protocol boundary
Historical BBRL: one trajectory per sampled MDP, offline and online timing distinguished, no explicit computation budget passed to agents. AETHER prospective evaluation remains a separate matched-information/matched-computation/wall-clock protocol. No equivalence claim.

## Research controls
No gate promotions, confirmatory N=500 runs, tuning campaigns, or paper drafting without explicit authorization. Gate states unchanged: G0 open; G1 not passed; G2/G3/G4/G5 open or incomplete; G6 not frozen. Full repository test suite not run.

## Next priority
Acquire exact BBRL 2.0 source snapshot and S2/S3 bytes through a functioning retrieval channel. Hash source archive and extracted tree; inspect SBOSS parser, CMake and license; then perform isolated native build and distinct-value sentinel test. If acquisition remains blocked, preserve the blocked state rather than manufacture evidence.
