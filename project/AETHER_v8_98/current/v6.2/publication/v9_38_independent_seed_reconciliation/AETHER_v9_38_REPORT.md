# AETHER v9.38 — Independent seed reconciliation and fail-closed launcher contract

## Decision

**STAGE 2 BLOCKED.** This release independently rescans the currently available integrated archive, reconciles the embedded v9.17 and Track B v4 seed manifests, and adds a fail-closed manifest validator contract. It does not reproduce the exact v9.17 parent snapshot, prove RNG-stream disjointness, generate confirmatory seeds, or execute experiments.

## Independent archive rescan

The current integrated archive contains **2,099 JSON paths**. One file, `historical/TrackB_release_v4/execution/logs/confirmatory_console.json`, is empty/malformed and could not be parsed. The remaining 2,098 JSON files were parsed. A broad recursive scan of integer values beneath keys containing `seed` found 119,821 occurrences and 51,849 distinct values across the whole current archive.

For a parent-like comparison, the v9.17 confirmatory folder itself was excluded to avoid counting the manifest under audit. This leaves **2,093 JSON files**, 119,307 broad seed-like integer occurrences, and **51,541 distinct values**. The 206 v9.17 confirmatory root seeds have **zero numeric collisions** against this current parent-like set.

This is a stronger current-snapshot rescan, but it is **not an exact reproduction** of the historical claim of 2,047 JSON files and 51,531 integer values. The original parent snapshot and `archive_seed_values.json` export are absent. The current archive is a later superset, and the count difference is not explained away.

## Historical manifest reconciliation

The actual `seed` entries were extracted from the embedded manifests:

| Manifest | Roots / seeds | Unique |
|---|---:|---:|
| v9.17 Track B pair-aware confirmatory | 206 | 206 |
| v9.17 blinded pilot | 100 | 100 |
| Track B v4 confirmatory plan (unused) | 395 | 395 |
| Track B v4 development | 1,412 | 1,412 |

All pairwise numeric intersections among these four embedded sets are zero. In particular, v9.17 confirmatory roots do not overlap the v9.17 pilot, Track B v4 development roots, or Track B v4 confirmatory-plan roots; the two Track B v4 sets are also numerically disjoint. The Track B v4 confirmatory manifest explicitly classifies its 395 roots as `confirmatory_seed_plan_only_unconsumed`; these are historical plan material, not a new Stage 3 pool.

Numeric root equality checks do not establish disjointness of `SeedSequence` descendants, transformed seeds, 32-bit decision seeds, or other derived RNG streams. They also do not establish complete historical coverage.

## Fail-closed launcher contract

Added `src/aether_v6/confirmatory_manifest_guard_v938.py`. It contains no RNG calls and no seed-generation or experiment-execution path. It requires:

- a Stage 2 gate explicitly marked frozen and Stage 3 authorization;
- a frozen manifest ID, exact protocol hash, and independently approved manifest hash;
- unique root IDs and numeric seeds, permitted primary/reserve roles, all roots unused;
- exact root/unique counts and no overlap with caller-supplied forbidden historical/development/pilot values.

It is a validator contract, not an operational launcher. No actual frozen manifest or authorization is present, so the guard correctly refuses the current blocked gate.

## Validation and limitations

Focused tests cover valid fixture acceptance and fail-closed rejection for stale hashes, duplicate roots/seeds, forbidden overlap, consumed roots, wrong protocol, wrong manifest ID, and blocked Stage 2/Stage 3 authorization. The fixture seeds are synthetic test constants only; they are not candidate confirmatory seeds and are not added to any project seed ledger.

No confirmatory seeds were generated. No experiments were run. Independent review remains pending.
