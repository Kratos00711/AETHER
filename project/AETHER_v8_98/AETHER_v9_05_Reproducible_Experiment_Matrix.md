# AETHER v9.05 — Reproducible Experiment Matrix

## Outcome
Implemented a deterministic, fail-closed experiment matrix and run ledger for native BBRL work. This version defines and audits experiment conditions; it does **not** execute a comparative benchmark or claim algorithmic superiority.

## 16 completed tasks
1. Added a typed condition schema for BEBAgent and BFS3Agent.
2. Added strict algorithm-specific parameter validation (beta; K/C/D).
3. Added safe condition and pair identifiers.
4. Added deterministic, domain-separated seed derivation.
5. Made paired conditions share offline and run seeds through their pair ID.
6. Captured immutable test-experiment SHA-256 identity.
7. Captured distinct accurate/inaccurate prior-artifact SHA-256 identities.
8. Added pair invariants for algorithm, environment, parameters, seeds, and test input.
9. Rejected duplicate condition IDs and duplicate prior labels/artifacts.
10. Added deterministic randomized execution ordering with an explicit order seed.
11. Added canonical plan hashing and atomic plan writes.
12. Added plan reload and tamper detection.
13. Added exact artifact-binding coverage and pre-execution rehash verification.
14. Added a resumable per-condition run ledger with attempt counts and terminal-state protection.
15. Added fail-closed completion/admission and aggregate manifest generation.
16. Added regression coverage for malformed plans, seed/input mismatches, artifact mutation, incomplete ledgers, retries, and result hashes.

## Concrete GC matrix artifact
Four planned conditions were generated from the previously used v8.96 GC test experiment and prior files:
- BEBAgent, beta=1.0, accurate prior
- BEBAgent, beta=1.0, inaccurate prior
- BFS3Agent, K=1, C=2, D=15, accurate prior
- BFS3Agent, K=1, C=2, D=15, inaccurate prior

Each algorithm-specific prior pair shares its offline seed and run seed. Accurate/inaccurate priors are separately hashed; both members of a pair share the same test experiment serialization. The artifact-binding audit rehashed all four condition bindings successfully.

The initial run ledger remains PLANNED. No new benchmark runs were launched in v9.05, and no results have been admitted from this plan.

## Validation
- v9.05 tests: 27 passed.
- Focused BBRL/FDM/budgeted-subprocess regression: 461 passed, 910 deselected.
- Python compile check: passed.
- Plan round-trip/hash/tamper tests: passed.
- Artifact binding audit: 4/4 conditions matched their recorded input and prior hashes.

## Interpretation and limits
This is experiment-design and provenance infrastructure, not scientific evidence. v9.03 BFS3 and v9.04 BEB smoke runs remain separate plumbing tests; they are not treated as a paired comparison. The v9.05 GC plan is not yet executed. Fair compute accounting, full confirmatory runs, independent reproduction, statistical analysis, and open historical issues remain for later versions.
