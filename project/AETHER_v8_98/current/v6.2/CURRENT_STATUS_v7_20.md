# AETHER v7.20 — Spawned DQN, Evaluation Preflight, and Lifecycle Evidence

**Date:** 4 December 2026  
**Active branch:** `current/v6.2`  
**Previous checkpoint:** v7.19  
**Current checkpoint:** v7.20

## Engineering changes

### 1. DQN CPU spawn repeatability
- Added a repeatability test that executes the serializable DQN worker through the actual `multiprocessing` spawn boundary twice.
- Compares returned outputs, native-work unit/count, training environment steps, inference actions, and held-out episode count.
- Confirms the training and test phase timing fields are populated and that outer spawn isolation provenance is attached.
- CUDA/GPU determinism remains explicitly unverified; the test is CPU-only.

### 2. Development-only evaluation preflight
- Added `evaluation_preflight_v720.py`.
- The family runner can now accept an optional draft evaluation contract and method ID. If supplied, contract integrity and method membership are checked before worker creation.
- Unfrozen contracts reject confirmatory execution. The preflight reports that it performs no seed allocation and does not authorize confirmatory work.
- Existing calls without a contract retain their previous behavior; this is an opt-in development guard, not a global preregistration enforcement claim.

### 3. Human cost-model review workflow
- Added `cost_model_review_v720.py` to record reviewer identifier, explicit decision, evidence digest, assumptions, native-unit definitions, sensitivity scenarios, applicability scope, and review timestamp.
- Canonical SHA-256 protects record integrity. The reviewer identifier is asserted metadata, not cryptographically authenticated identity.
- Only explicitly approved and integrity-valid review records can be exported through `cost_model_evidence_map()` into the v7.19 contract builder.
- Approval records disposition; it does not prove scientific correctness. Independent reviewers must still inspect the evidence and judge model applicability.

### 4. Actual lifecycle-record validation
- Added `validate_recorded_lifecycle_phases()` to check each family's required phase timing fields on a completed resource record.
- Integrated this check into the family repeatability tests. All registered family fixtures exercised by the repeatability module passed.
- This verifies phase fields are populated and finite/nonnegative; it does not prove perfect phase boundaries or scientific equivalence of work.

## Validation

- v7.20 focused contract/review/lifecycle/envelope group: **45 passed**.
- DQN CPU spawn repeatability: **1 passed** (8.08 s).
- Complete family repeatability module after lifecycle assertions: **8 passed** (21.94 s).
- Complete test collection: **599 tests collected**.
- Partitioned execution: partitions 1, 3, and 4 passed (**161**, **165**, and **148** tests); partition 2's 124 tests passed when split into smaller groups and individual files.
- One mixed run of six partition-2 files timed out after partial progress; each of those six files passed when executed in smaller isolated groups. This indicates an order/interaction or runtime issue in the combined process and is not hidden as a clean partition pass.
- The one test under `publication/faculty_draft_2026-12-04/` was separately executed and passed (**1 passed**). It is a frozen Track B v4 claim audit; no manuscript edits were made.
- Python compilation, AST parsing, and JSON validation are recorded in the final workspace audit after this status file is created.

**Interpretation:** all 599 collected tests have been executed successfully across smaller partition/file runs, but there was no single clean full-suite run and one mixed subset timed out. Therefore the full integrated suite remains **NOT VERIFIED as one clean run**. Do not present this as an uninterrupted 599-test pass.

## Scientific status — unchanged

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

No confirmatory seeds, benchmark-scale experiments, tuning campaigns, independent replications, or gate promotions were performed. Historical P0–P11, Track A, Track B v1–v4, and frozen Track B v4 confirmatory evidence remain unchanged. No paper-writing work was performed.
