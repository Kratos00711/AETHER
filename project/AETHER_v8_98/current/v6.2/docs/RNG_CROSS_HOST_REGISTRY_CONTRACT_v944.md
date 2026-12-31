# AETHER RNG handoff registry contract

**Status:** interface and operational requirements specified; no cross-host service is deployed or validated. This document does not authorize seed allocation or confirmatory execution.

## Current implementation boundary

`src/aether_v6/rng_handoff_registry_v944.py` implements an atomic SQLite registry for processes that use the same file-backed database and manifest hash. Its unique keys reject duplicate uint32 values within one manifest and duplicate `(root_id, purpose)` handoffs within that manifest. The tests exercise independent SQLite instances and spawned processes against one local database file. The v9.44 bindings now also provide atomic batch registration and the active BMPS manifest-mode adapter registers each narrowed GP optimizer and episode seed before returning it to the protocol. Focused synthetic tests cover complete batch commit, rollback on collision, and the BMPS integration count. These tests do not establish a cross-host guarantee, global uniqueness across manifests, or reliable locking on a network filesystem.

## Required service behavior

Any production/shared backend used for prospective study streams must provide:

1. **A declared namespace.** Every registration carries project ID, protocol/study ID, allocation epoch, panel, manifest SHA-256, root ID, RNG role, purpose, complete parent/child lineage, effective generator and narrowed seed value when applicable, source code/environment hashes, and requester identity.
2. **Transactional uniqueness.** An atomic server-side constraint rejects a repeated effective seed within its declared collision domain, even when registrations arrive concurrently from different hosts or different manifests. Root/purpose identities are also unique. The uniqueness domain is declared before allocation and recorded in every receipt.
3. **Idempotent retries.** A stable request ID makes retries return the original receipt. Reusing a request ID with different payload is a hard conflict. A committed handoff is never silently replaced.
4. **Durable, append-only audit.** Store accepted and rejected registration attempts, timestamp, host/process identity, manifest/protocol hashes, lineage, conflict details, and service version. Corrections are appended as superseding events; records are not edited or deleted.
5. **Fail-closed behavior.** If the backend cannot establish a committed registration, the caller must not consume the handoff or begin the corresponding run. No offline/local fallback may silently broaden the collision domain.
6. **Access control and integrity.** Authenticate clients, authorize allocation by project/study/panel, validate SHA-256 values and role vocabulary, and protect receipts/audit export against modification. Secrets are not stored in manifest rows.
7. **No lease-based reuse.** Registration is permanent for the allocation epoch. Expired workers, timeouts, crashes, or abandoned runs do not make an effective seed available again.
8. **Verified deployment semantics.** Select a transactional database/service with documented cross-host consistency and durability. A shared SQLite path is not a deployment substitute unless the filesystem and locking model are independently validated.

## Registration lifecycle

1. The study owner freezes the protocol and unused seed manifest only after required gates and authorization are recorded.
2. The launcher verifies manifest ID/hash, protocol hash, panel, role, and gate state locally.
3. Before constructing a narrowed integer seed or executing a stochastic call, the launcher submits the complete lineage and intended collision domain to the registry.
4. The service commits or rejects atomically and returns a signed or otherwise verifiable receipt. The launcher records the receipt beside run outputs.
5. On interruption, the launcher retrieves the original receipt by idempotency key. It never asks for a replacement seed under the same purpose.
6. An independent auditor exports registrations and reconciles them against manifests, code/environment hashes, and preserved run outcomes.

## Collision policy

- Distinct root literals alone do not prove disjoint derived streams.
- SeedSequence roots and spawn keys remain the primary lineage. Register every integer reduction or transformation at the point of handoff, including optimizer random states, episode seeds, bootstrap seeds, XOR/arithmetic derivations, and framework/library adapters.
- A uint32 collision in the declared prospective panel namespace is rejected across methods and roles unless a preregistered common-random-number design explicitly declares that exact reuse as paired. Approved reuse is represented as one shared registration with multiple consumers, not multiple independently allocated seeds.
- Historical/development material is imported into a separate, labelled reconciliation namespace. No prospective disjointness claim is made until ownership, transformations, and lineage have been reconciled and independently reviewed.

## Required validation before claiming cross-host uniqueness

- Run concurrent allocation from at least two distinct hosts against the deployed service and verify one winner for a duplicate collision key.
- Repeat under client retry, process crash, host loss, service restart, and network partition; verify no unregistered execution, duplicate receipt, or seed reuse.
- Test same request/same payload idempotency and same request/different payload rejection.
- Verify uniqueness across distinct manifests inside the declared collision domain.
- Verify access control, append-only audit export, receipt verification, backup/restore, and disaster recovery.
- Have an independent reviewer inspect service configuration, schema/constraints, test evidence, and the lineage reconciliation.

## Current closure state

| Requirement | State |
|---|---|
| Local multi-process SQLite uniqueness on one file and one manifest | Tested in development; scoped as stated |
| Atomic batch handoff registration for active BMPS manifest mode | Implemented and focused synthetic tests pass; does not cover every experimental caller |
| Durable shared backend contract | Specified by this document |
| Cross-host service deployment | Not present |
| Cross-manifest prospective collision domain | Not enforced by current SQLite implementation |
| Historical/transformed seed ownership reconciliation | Open |
| Independent RNG review | Not performed |
| Confirmatory allocation or execution | Not authorized; not performed |

The RNG maintainer owns the service implementation/deployment and operational tests. The project owner owns namespace policy and any prospective allocation authorization. An independent reviewer owns review of lineage and registry evidence.
