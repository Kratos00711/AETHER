# G6 report v4 — preregistration, seed integrity and freeze

**Decision: PASSED — technical preregistration freeze only.** No confirmatory root has been consumed and no confirmatory outcome has been collected.

## Frozen design artifacts

The full Track B v4 preregistration, analysis plan, gate specification, computational environment, methods, and G1–G5 development reports/results were fixed before confirmatory seed generation. The preregistration is committed as `prereg-text-v4-frozen`; the gate definitions were separately frozen before any v4 development roots were generated.

## Confirmatory seed allocation

A fresh seed family was generated using OS-backed cryptographic randomness after the preregistration and G1–G5 development outcomes were fixed.

| Condition | Primary roots / replications | Reserve | Registered total |
|---|---:|---:|---:|
| G1 | 64 | 7 | 71 |
| G2 Monte Carlo replications | 100 | 11 | 111 |
| G3 | 64 | 7 | 71 |
| G5 H2 | 64 | 7 | 71 |
| G5 H3/H4 paired family | 64 | 7 | 71 |
| **Total** | **356** | **39** | **395** |

The G5 H3/H4 allocation is a single paired root family used by both conditions, not two independent sets of 71. G4 remains a locked tuning/held-out parity audit and has no additional confirmatory root family.

## Disjointness audit

The audit scanned all **219 legacy Track B JSON files**, extracting **6,522 unique historical seed values**. It compared those against all **1,412 unique v4 development seeds** and the **395 unique confirmatory seeds**.

- Confirmatory seed duplicates: **0**.
- Confirmatory root-ID duplicates: **0**.
- Confirmatory overlap with historical seeds: **0**.
- Confirmatory overlap with v4 development seeds: **0**.
- Manifest/ledger root-ID mismatch: **none**.
- Manifest SHA-256 recorded in the ledger and verified: **yes**.
- Confirmatory ledger entries not marked `unused`: **0**.

The audit result is `results/dev/confirmatory_seed_audit_v4.json`.

## One-shot ledger controls

`src/aether_v4/seed_ledger.py` implements hash-checked, one-shot root consumption. It uses an exclusive lock file to prevent concurrent ledger updates, writes state by atomic replacement, records UTC consumption time and run ID, rejects unknown IDs and incorrect seed values, and rejects second use. A reserve root is unavailable until a primary root in the same gate has been retired. Retirement requires an explicit reason and an outcome-inspected interruption; an interrupted chunk with no inspected outcome must be resumed rather than retired.

The tests exercise successful single consumption, repeated-use rejection, unknown-root/incorrect-seed rejection, reserve gating, and the no-inspection resume rule. The confirmatory ledger itself was not consumed in these tests.

## Development-only dry run

The G6 dry run uses v4 development roots only. It exercises the exact reference and public-information allocator path, then compares the confirmatory ledger byte-for-byte before and after. It confirms that all 395 confirmatory entries remain `unused` and `consumed_count=0`. It does not load confirmatory outcomes because none exist.

Result: **PASS** — `results/dev/g6_dryrun_v4.json`.

## Freeze integrity snapshot

`prereg/freeze_integrity_v4.json` records the SHA-256 digest of each project input/source/report/result file in the frozen package (excluding the manifest itself to avoid self-reference). `scripts/verify_freeze_v4.py` checks the complete path set, all recorded hashes, gate pass flags, disjointness, dry-run integrity, and unused ledger status.

## Boundary of the decision

G6 certifies a technically frozen design and seed-control workflow. It does **not** mean confirmatory experiments have been run or that any confirmatory hypothesis has passed. Independent domain-expert review, author declarations, institutional AI-use approval, IP/release permissions, and venue formatting remain author-owned requirements before submission.
