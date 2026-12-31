# AETHER v9.35 — Archive-wide seed/RNG inventory and disjointness audit

## Decision

**BLOCKED — partial static inventory only.** This audit does not certify seed-domain disjointness and does not authorize Stage 3. No confirmatory seeds were generated and no experiments were run.

## Coverage

The audit searched the integrated v9.34 workspace with a repository-wide text-pattern pass. It surfaced **3,264 candidate files** and **121,297 matching lines** containing seed/RNG terminology. Pattern extraction yielded **100,694 explicit-seed-literal candidate occurrences**, **48,760 distinct literal values**, **9,917 values repeated across multiple sources**, and **943 RNG API/constructor mentions**. These are *candidate counts*, not verified unique random seeds: broad keys, prose, repeated documentation, and mirrored historical copies generate false positives.

The large active-branch development ledger `current/v6.2/results/dev/uct_v6_44_seed_ledger.json` is present (8,991,130 bytes; SHA-256 `f20a19b2ec5a412650b86808357e68cfe1125c5718e179c9239ab6a9a944d299`) and contains explicit `search_seed` records. Its path classifies it as development evidence, not a confirmatory pool.

The inventory surfaced named confirmatory/prospective candidates, including `current/v6.2/publication/v9_13_independent_scientific_audit/v9_17_trackb_pair_aware_confirmatory/CONFIRMATORY_SEED_MANIFEST.json` and frozen Track B v4 confirmatory manifests. They are historical artifacts requiring provenance reconciliation; their presence does not mean they are approved for the current BMPS/AETHER Stage 3 design.

## Classification policy

Candidate source files are provisionally categorized by path/context as development, training, validation/tuning, historical test/evaluation, historical unresolved, prospective/held-out unverified, or unknown. The inventory preserves per-source SHA-256 and matching line locations. This classification is a triage aid, not an authoritative declaration of the experimental role of every seed.

## Disjointness result

**Not established.** Literal-value repetition is flagged, but a repeated integer may be a documentation duplicate or a reused seed in distinct experiments. Conversely, distinct literals do not establish independent streams when values are derived, truncated, hashed, passed through `SeedSequence`, or consumed through shared RNG state. No complete derivation graph or runtime stream audit is available from this static scan.

## Coverage gaps / blockers

1. Thirteen nested ZIP archives were identified and SHA-256 hashed but not expanded. Their contents remain uninspected.
2. Binary/compressed `.dat`/`.zz` payloads, notebooks, and oversized artifacts were not comprehensively parsed.
3. Pattern extraction is intentionally broad and requires semantic review; raw candidate counts must not be interpreted as counts of independent seed assignments.
4. Historical Track A/Track B manifests, development ledgers, validation manifests, and prospective manifests need explicit ownership, purpose, and derivation-domain reconciliation.
5. RNG constructors, seed derivation, and shared runtime state need code-path tracing before stream disjointness can be claimed.

## Gate

- Archive-wide text candidate search: **performed**.
- Candidate source hashes and line locations: **recorded**.
- Historical/development/prospective classification: **provisional**.
- Nested archive and binary coverage: **incomplete**.
- Seed-domain disjointness: **not certified**.
- Confirmatory seed generation: **not performed**.
- Experiment execution: **not performed**.
- Stage 3 admission: **blocked**.

Next work should expand nested archives, inspect the exact seed-manifest and ledger schemas, reconcile duplicate source copies versus true reuse, and trace RNG derivation in active experiment launchers. Only after that should a frozen seed-domain design be considered; this audit itself must not mint seeds.
