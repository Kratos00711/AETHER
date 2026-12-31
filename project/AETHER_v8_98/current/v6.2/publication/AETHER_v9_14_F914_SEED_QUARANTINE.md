# v9.14 F914 seed-family ownership note

**Classification:** historical source-reported seed family; quarantine from reuse pending independent lineage review. This note records existing archive contents. It does not allocate, generate, or test seeds.

## Family identification

The v9.14 protocol and `run_s1_s2.py` define `F914` as the inclusive integer range **914000001–914004096 (4,096 values)** and pass each value to the corrected-replication `g3` allocation path. The shipped `s1_s2_results.json` reports `n_roots: 4096` for `S1_simulation_cross_check_F914`; it reports all four method means within the stated 4-standard-error acceptance threshold. These shipped files' SHA-256 values match the slim-package `SHA256SUMS.txt`.

**Ownership disposition:** assign the entire numeric range to the historical v9.14 S1 cross-check for seed governance. Treat all 4,096 values as **potentially consumed and unavailable for reuse** unless an independent reviewer establishes otherwise. This is based on v9.14's protocol, source and shipped result report; the current project has no per-root use receipt or F914 seed manifest proving runtime consumption root by root.

## What the v9.14 disjointness report establishes

The shipped `seed_disjointness_v914.txt` reports a pre-run search of an earlier `AETHER_v8_98` workspace: 45,722 distinct 9–10 digit whole numbers collected from JSON, Python, Markdown, text, CSV, TSV and YAML files; zero exact family members found. Its own limitation excludes numbers shorter/longer than 9–10 digits, binary files and unlisted formats. The scan is not the current archive's complete inventory and says nothing about transformed values, streams, runtime call paths or other hosts.

The literal scan performed against the supplied v9.14 inner ZIPs finds only the two range endpoints as whole-number literals; the runner constructs the family with `range(914000001, 914004097)`. This supports the range definition, not complete consumption receipts or stream-disjointness. The current v9.35/v9.38 seed inventories remain partial for this family until the range is explicitly represented and checked against all historical/prospective namespaces and transformations.

An exact membership query against v9.35's stored `explicit_seed_literals` array found **zero** values in F914. That inventory describes the integrated v9.34 workspace (3,264 candidate sources / 100,694 candidate literal occurrences) and predates the supplied v9.14 candidate archive. The zero-hit result is therefore expected scope exclusion, not evidence that F914 was unused or disjoint. The v9.35 inventory itself already states disjointness is not established.

## Evidence limits and action

The S1 exact values and 4,096-root Monte Carlo cross-check are historical outputs shipped in the candidate archive. They have not been reproduced in this continuation and do not constitute the planned BMPS or external comparator comparison. The v9.14 protocol states it was post-result and not independent. No method superiority claim or current Stage 2 gate is promoted.

**RNG maintainer:** add this interval to the authoritative historical-ownership reconciliation as `reported-consumed/quarantined`, locate an original run receipt or confirm its absence, test collisions against all seed manifests and arithmetic/XOR/narrowing transforms, and produce an independent disjointness audit. Keep P7 open until that work is independently reviewed.

**Project status:** P7 remains open; Stage 2 remains open and unfrozen; no confirmatory work was started here.
