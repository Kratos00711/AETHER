# P9 integrity report — Track A v2

The Track A work was performed against a read-only extraction of the original AETHER P0–P11 release. No P9 runner, P9 test-seed stream, or P9 raw output was modified or rerun.

`p9_integrity_manifest.json` records SHA-256 comparisons between the original release ZIP and the read-only extracted project for:

- E1–E7 confirmatory result JSON files, including E3 Amendment 2;
- `P9_RUN_INDEX.json`;
- `P9_TEST_SEED_USAGE.json`;
- `prereg_v1.md`;
- `freeze_integrity.json`.

All 11 file hashes match the corresponding members of `AETHER_P0-P11_Final_Audited_Release_2026-11-29.zip` exactly. The release ZIP itself has SHA-256:

`b1765c1fdc4fadaf5092f709764f3559c9d1065c715124900d48d660aff63ff8`

This is a read-only integrity comparison. It does not imply that the original confirmatory experiments were rerun or independently reproduced.
