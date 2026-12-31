# AETHER v9.45 — archive continuation and closure dossier

Checkpoint parent: v9.44. Active branch remains `current/v6.2`. This is an additive documentation/audit checkpoint; prior files and historical/frozen evidence are retained.

## Evidence boundary
The source master ZIP passed `ZipFile.testzip()` before extraction. It contains 6,319 entries and 13 nested ZIPs. See `NESTED_ARCHIVE_INVENTORY.json`; each nested ZIP was integrity checked and expanded beneath `expanded_nested_archives/`. No confirmatory seeds or experiments were created or run.

## Implementation and RNG audit
The v9.44 status records SQLite process-shared uint32 handoff uniqueness only for workers sharing the same database file, manifest hash, and reliable SQLite locking; this is not a distributed multi-host guarantee. Existing v9.40 inventory remains static and includes callsites whose runtime reachability is unproven. v9.43 integration covers selected paired-development runner roles but explicitly leaves all legacy callsites, optimizer/bootstrap/diagnostics/transformed seeds and launcher enforcement incomplete. Therefore RNG exit condition is NOT MET. Ownership/disjointness across derived streams is not established. Legacy XOR/arithmetic mappings and historical seed namespaces remain unresolved; independent review is required.

## Stage 2 gate status
P1–P11 remain open unless supported by an explicit passing gate record; no statuses are promoted by this checkpoint. BMPS cost-grid/shortlist interpretation and source/comparator fidelity need independent adjudication; depth-2 exact-oracle validation, dual reward reporting, development variance/power and practically relevant effect criteria need protocol-linked evidence. Track B v4 pair-aware baseline semantics require source audit and independent review. Stability/tie rules, per-method resource parity, and locked analysis/environment hashes are not all evidenced as closed in the v9.44 checkpoint. Stage 2 remains OPEN and unfrozen. Stage 3 and confirmatory execution remain unauthorized.

## Scientific framework scope
Current evidence describes a one-step EVPI-reduction candidate. The archive does not establish a complete THINK–PROBE–ACT implementation or validated claims for EVPI versus finite-computation regret decomposition, CRR, adaptive stopping, information gathering, shared budgets, multi-step behavior, or failure/no-benefit regimes. These require explicit definitions, implementation traces, synthetic unit cases and independent domain/statistical review before scientific claims.

## Gate-by-gate closure requirements / owners
- P1–P4 (protocol semantics, depth-2, comparator fidelity, Track B pair-aware baseline): project methods/domain owner to resolve ambiguities; attach source-linked tests and reviewer sign-off.
- P5–P6 (development variance/power, MDE): statistical owner to define estimand, variance source, multiplicity, power targets and sensitivity; development-only data only.
- P7 (seed inventory/disjointness): RNG maintainer to reconcile full historical/prospective inventories and derived streams; independent reviewer to reproduce.
- P8–P9 (resource parity, analysis/environment): runner owner to lock isolated accounting, scripts, dependencies and hashes.
- P10 (independent review): external independent domain and statistical reviewers; not completed here.
- P11 (execution authorization): project owner explicit written authorization after applicable gates pass.

## Next actions
1. Build AST/runtime callsite reachability map against all active launchers and adapters; migrate each reachable stochastic role to manifest-bound streams and add bypass guards.
2. Resolve named BMPS/Track B protocol ambiguities with evidence, then add synthetic tests and only development validation.
3. Review the expanded 13 nested archives and reconcile seed ownership, representations and collisions; obtain independent reproduction.
4. Complete framework definitions and synthetic failure/no-benefit cases.
5. Close P1–P10 with evidence and independent review; request explicit P11 authorization separately. Do not freeze or run confirmatory work beforehand.

## Validation boundary
This checkpoint records archive integrity and nested-ZIP integrity only. It does not rerun the inherited 43-test result or claim new code validation, protocol closure, independent review, or scientific acceptance.
