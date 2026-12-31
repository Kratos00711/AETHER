# E6: workspace layout move plan (PROPOSAL ONLY: nothing was moved or deleted)

Workspace `AETHER_v8_98` is about 680 MB with 394 top-level entries. Counts by filename pattern (measured):
| Pattern | Count |
|---|---|
| `CURRENT_STATUS_*` | 117 |
| `WORKSPACE_SHA256SUMS_*` | 78 |
| `STATE_*` | 56 |
| `WORKSPACE_MANIFEST_DELTA_*` | 42 |
| `AETHER_*` documents | 39 |
| `WORKSPACE_SHA256_MANIFEST_*` | 33 |
| `SHA256SUMS*` | 11 |

**Proposed layout:** keep at top level only `README`, `LICENSE`, `CITATION.cff`, `current/`, `release/` (the slim package) and `archive/`. Move the status, state, manifest and checksum families into `archive/history/` unchanged, record every move in a new manifest (old path, new path, SHA-256), and leave `historical/`, `external_evidence/` and `source_archives/` byte-identical. **Do not delete anything. Get your approval before any move.**
