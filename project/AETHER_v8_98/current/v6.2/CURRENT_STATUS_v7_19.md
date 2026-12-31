# AETHER v7.19 — Comparator Repeatability and Preregistration Contract Status

**Date:** 4 December 2026  
**Active branch:** `current/v6.2`  
**Latest workspace checkpoint:** v7.19  
**Base:** v7.17 full workspace

## v7.18 — family repeatability and lifecycle registry

Added repeatability fixtures for:
- VOC static and dynamic policies (spawn-isolated);
- BMPS full multi-stage protocol (spawn-isolated);
- BAMCP Arena and delayed Chain Arena (spawn-isolated);
- generic finite-horizon UCT (spawn-isolated);
- DQN CPU training/evaluation lifecycle (two independent in-process constructions/executions; CPU only).

Bandit and Exact-DP spawn repeatability checks from v7.12 remain in place. The tests compare deterministic outputs and native work counters; outer resource timing is deliberately excluded from equality because it is measurement noise.

Added `validate_lifecycle_registry()` to check exact coverage against the actual `FAMILY_ADAPTERS` registry and validate required/optional phase declarations. This is schema consistency, not proof that the adapter truly executes every declared phase.

## v7.19 — evaluation contract and worker-envelope hardening

Added `evaluation_contract_v719.py`, which builds a deterministic draft comparison contract with:
- method IDs and full comparator specifications;
- pairwise objective, evaluation-unit, held-out-world and budget parity checks;
- explicit evidence digest requirement for shared cost models when native work units differ;
- canonical SHA-256 contract integrity;
- mandatory `draft_not_frozen` status.

The contract does not validate the scientific appropriateness of a cost model and does not authorize confirmatory runs. Human review and preregistration freeze remain separate steps.

Hardened the existing `aether.spawn-result.v1` worker envelope with explicit 256 MiB output and 4 MiB record transport limits on creation and decoding. The schema identifier and payload fields remain unchanged. These are transport limits, not algorithmic resource budgets.

## Validation

- New evaluation-contract, lifecycle-registry and envelope focused group: **25 passed**.
- VOC static/dynamic spawn repeatability: **1 passed**.
- BMPS spawn repeatability: **1 passed**.
- BAMCP Arena spawn repeatability: **1 passed**.
- BAMCP Chain Arena spawn repeatability: **1 passed**.
- UCT spawn repeatability: **1 passed**.
- DQN CPU lifecycle repeatability: **1 passed**.
- Python compileall for `src` and `tests`: passed.
- AST parse: 191 Python files, zero errors.
- JSON parse: 1,270 JSON files, zero errors.
- Full integrated suite: **NOT RUN / NOT VERIFIED**.

The repeatability tests do not establish CUDA/GPU determinism, cross-platform bitwise determinism, or author-code fidelity. Spawn repeatability for DQN remains unverified; the CPU lifecycle was repeated in-process. No confirmatory seeds, benchmark-scale experiments, tuning campaigns, or independent reviews were run.

## Scientific gate status — unchanged

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

Historical P0–P11, Track A, Track B v1–v4 and frozen confirmatory evidence remain preserved. No manuscript work was performed in this batch.
