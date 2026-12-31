# AETHER comparison scope decision — 2026-12-07

**Owner decision:** Planned Stage 2 comparisons will run on one designated laptop. Multi-machine execution and a cross-host registry are deferred to future scope. This does not waive single-host seed ownership, lineage, disjointness, launcher enforcement, or reproducibility requirements. No confirmatory seed or experiment was started by recording this scope.

## Consequences for open gates

- P7 no longer requires deploying a cross-host database for this study. Use the existing file-backed SQLite registry only on a local disk on the designated host; do not place it on a network share. P7 remains open until seed ownership/derived-stream disjointness and relevant runtime launcher paths are reconciled and the single-host registry contract is validated for the exact panel.
- P8 is laptop-specific. Resource evidence and prospective caps must name the machine and software image. Existing resource pilots are not enough to approve canonical caps because full BMPS budgets and matched resource-quality evidence are incomplete.
- P9 must bind the exact laptop environment, analysis, inputs, protocol and run receipts. The current pip-freeze inventory is not a complete lock or clean reproduction.
- Stage 2 remains open/unfrozen; P11 remains conditional. Stage 3 remains unauthorized.


## Local registry implementation update

Added `src/aether_v6/single_host_rng_registry_v952.py`. It selects `%LOCALAPPDATA%\AETHER\RNGRegistry\handoffs.sqlite3`, validates that the resolved path is on a persistent local Windows volume, rejects UNC/network storage, and never resets registry history. It deliberately does not claim cross-host behavior. Targeted validation of this helper plus the v9.44 process-shared registry and manifest bindings: **18 passed, 1 skipped**, three non-failing existing warnings. The helper is not yet the default of every historical/current launcher; P7 remains open for panel-specific lineage and runtime-path proof.
