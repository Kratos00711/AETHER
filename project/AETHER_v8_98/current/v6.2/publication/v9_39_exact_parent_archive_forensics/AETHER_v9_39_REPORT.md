# AETHER v9.39 — Exact-parent archive forensics

## Decision

**STAGE 2 BLOCKED.** The exact parent archive named by the v9.17 execution record has been located and independently scanned. The archive identity is now grounded, but the historical scan counts recorded in the v9.17 seed manifest are not reproduced by the independent scanner. The missing original extraction script and `archive_seed_values.json` prevent exact reproduction of the historical extraction procedure.

## Parent archive identity

- File: `AETHER_MASTER_COMPLETE_ALL_HISTORY_v9_11_PLUS_v9_13_PLUS_v9_14_PLUS_v9_15_PLUS_v9_16_PROTOCOL.zip`
- Bytes: 185,390,472
- ZIP entries: 5,634
- SHA-256: `cafdc2ab7ff4d087ac98f50e832cec6e7541e6cf02b53614082621580680e701`
- Basis: the v9.17 execution preflight explicitly identifies the v9.16 complete master archive as its parent; this archive is the retained v9.16 protocol archive.

## Independent JSON scan

The reproducible scanner in this release traverses each JSON object recursively. For every key whose name contains `seed` (case-insensitive), it collects all non-boolean integer descendants. It records malformed JSON rather than silently skipping it.

| Measure | Independent result |
|---|---:|
| JSON paths in parent ZIP | 2,050 |
| Successfully parsed JSON files | 2,049 |
| Malformed / empty JSON | 1 |
| Integer occurrences beneath seed-named keys | 130,024 |
| Distinct integer values | 53,777 |
| v9.17 confirmatory roots | 206 (206 unique) |
| Numeric root overlaps | 0 |

Malformed file: `AETHER_v8_98/historical/TrackB_release_v4/execution/logs/confirmatory_console.json` (empty file).

## Reconciliation against v9.17 historical claim

The embedded v9.17 confirmatory manifest records `archive_scan_json_files=2047` and `archive_seed_integer_count=51531`. The independent parent archive scan above yields 2,050 JSON paths (2,049 parseable) and 53,777 distinct integer values under the stated scanner. Thus the historical figures are **not reproduced**. The difference cannot be resolved from the retained artifacts because the original `/mnt/data/aether_work/archive_seed_values.json` export referenced by `CONFIRMATORY_RUNNER.py` is not present, and the exact extraction script used to produce it is not retained.

The v9.17 report's zero-collision statement is independently supported under this scanner: all 206 confirmatory roots are unique and none equals any of the 53,777 extracted parent values. This is numeric equality screening only. It does not establish disjointness of RNG descendants, transformed seeds, 32-bit decision seeds, or unrecorded seed domains.

## Scope and gate

- No confirmatory seeds generated.
- No experiments executed.
- No archived artifacts modified.
- Parent archive retained by reference and SHA-256, not duplicated inside the workspace.
- Stage 2 remains blocked pending recovery of the original seed-value export / extraction procedure, completion of RNG lineage and source coverage, protocol freeze, and independent review.

## Reproduction

Run `python scan_parent_archive_v939.py /path/to/the/exact-parent.zip --manifest /path/to/v9_17/CONFIRMATORY_SEED_MANIFEST.json`. The script emits a machine-readable report and does not create or consume RNG state.
