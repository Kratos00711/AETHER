# Seed-transform lineage reconciliation — v9.46 continuation

**Status:** static source inventory and algebraic triage only. P7 remains open. This does not establish historical ownership, runtime reachability, collision absence, or derived-stream disjointness.

## Inventory

A new AST pass scanned 307 Python files in active `src/aether_v6/`, `experiments/`, and `tools/`. It found 74 maximal seed-related arithmetic/XOR candidates in 45 files, with no parse errors: 11 XOR-only, one mixed XOR/arithmetic, and 62 arithmetic/bitwise. Collection-set intersection/union checks and non-seed arithmetic involving `len(seeds)` are excluded by regression-tested filters. Every listed expression carries its current source-file SHA-256 and line, normalized formula, operator set, and nearest recognized seed handoff/assignment context. The detailed source map is in `diagnostics/current_seed_transform_inventory_v946.json`; this document's companion adds ownership-review placeholders and algebraic notes.

The existing v7.30 experiment source classification is attached only where its source SHA exactly matches the current source. Those classifications are internal source review and explicitly leave runtime execution unverified.

## What algebra establishes

- XOR with a fixed constant is a deterministic bijection on a fixed non-negative integer domain. It does not add entropy or separate the transformed values from another stream.
- Addition by a fixed offset is injective absent modular truncation. Multiplication/addition under a finite-width mask can wrap; odd multipliers can permute a single counter sequence modulo 2^32, but provide no cross-root uniqueness guarantee.
- A transform such as `seed + iteration`, `seed ^ constant`, or `trajectory_seed * 1009 + step` can still overlap another transform's outputs when roots, ranges, widths, or counters differ. A formula review alone cannot determine whether those ranges were actually allocated or consumed.

## Concrete unresolved families

The inventory identifies current library paths including bandit `seed ^ 0xBADC0DE` followed by per-step `+ t*104729`/32-bit masking; VOC XOR salts and additive child indices; BAMCP `sim_seed ^ 0x9E3779B97F4A7C15`; BF-S3/FDM `trajectory_seed * 1009 + step`; nested-CV fold offsets; BMPS episode-level offsets; and the BMPS historical GP `root_seed + iteration` path. The last is now blocked by default and requires explicit `historical_compatibility`; archived callers and experiment scripts still need full reachability review.

Post-hoc UCT analyses also derive bootstrap/replicate seeds arithmetically. Their exact source formulas are catalogued, but historical source values and result receipts have not been joined to a complete global root ledger.

## Required next actions

RNG maintainer must join every candidate formula to the owning manifest/root range, determine exact consumer width and wrap behavior, reconcile historical and prospective owners (including F914's reported-consumed interval), and execute a deterministic collision/disjointness audit over the actual emitted handoffs. An independent reviewer must reproduce the mapping before P7 can close. No seed was generated and no experiment was run for this audit.
