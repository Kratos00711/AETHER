# Stage 0 — Input Integrity Verification

Date: 30 November 2026.

## Archive-level SHA-256

- Combined P0–P11 + Track A v3 archive: `79e310cc791c984ef557b8962cd25c27a97483af5cf702514310e1b63374a0eb`
- B0 definitions/audit archive: `99894d8bbfa00be7af066ec70592b5ec131af44c6c42c47cbb84c7ea3fce58f6`
- Track A v3 closeout archive: `d6859b8c6c23c629501ba918b66cd2672aea3b0abdeadbe57228fee222a2adc0`

## ZIP integrity and internal manifests

- Combined archive: ZIP CRC test passed; 417 P0–P11 files checked against `AETHER_Research/SHA256SUMS.txt`; 0 mismatches/missing files.
- Track A v3: 33 files checked against `TrackA_v3/docs/TrackA_v3_SHA256SUMS.txt`; 0 mismatches/missing files.
- B0 package: ZIP CRC test passed (6 entries). Its own checksum file was inspected; no source file was modified.
- Separate Track A closeout archive: ZIP CRC test passed (34 entries).

All original input archives remain untouched. The combined archive is copied into `TrackB/reference/` and extracted there as a read-only reference tree. The extracted reference tree is not a working source tree.
