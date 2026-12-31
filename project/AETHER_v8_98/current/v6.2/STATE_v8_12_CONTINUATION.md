# AETHER continuation state — v8.12

Active development line: `current/v6.2`. Parent v8.08. Latest v8.09–v8.12.

## Current files
- v8.09: `src/aether_v6/bayes_rl_bbrl_acquire_v809.py`; CLI `tools/acquire_bbrl_source_v809.py`.
- v8.10: `src/aether_v6/bayes_rl_bbrl_source_license_audit_v810.py`; CLI `tools/audit_bbrl_source_v810.py`.
- v8.11: `src/aether_v6/bayes_rl_bbrl_native_conformance_v811.py`; CLI `tools/build_bbrl_native_conformance_plan_v811.py`.
- v8.12: `src/aether_v6/bayes_rl_bbrl_differential_fixtures_v812.py`; CLI `tools/build_bbrl_differential_fixture_pack_v812.py`.

## Source status
No upstream source snapshot was acquired. DNS resolution failed for both GitHub REST and Atom endpoints. No full commit SHA, archive SHA-256, tree digest, C++ inventory, or native binary exists in this checkpoint. Public repository page metadata/changelog is available, but source tree and raw files are not.

## Next actions
1. Retry v8.09 acquisition only when this runtime can resolve GitHub; use the new REST/Atom and immutable archive fallbacks.
2. Once acquired, verify the v7.86 ingest manifest, archive SHA and tree digest before trusting the snapshot.
3. Run v8.10 on the real extracted source; inspect exact GPL text, CMake graph, agent declarations, parser registration and output/timing code.
4. Populate v8.11 source-line evidence for SBOSS `--delta` and `--C`; run independent parser regression against the actual C++ executable only after source review and explicit execution approval.
5. Adapt the real native CLI/output to the v8.01 envelope; do not assume BBRL supports JSON stdin/stdout.
6. Run v8.12 differential fixtures only after a reviewed native adapter exists; compare actions, values, posterior diagnostics and algorithm-specific counters separately.
7. Keep all results classified as fixture/development until independent reproduction and preregistration.

## Validation snapshot
16 new tests passed. They are mocked/synthetic. No native build, execution, parity, confirmatory result or gate promotion.

## Non-negotiable limits
Preserve P0–P11, Track A, frozen Track B and all prior checkpoints. Do not promote G0–G6. No confirmatory N=500 experiments, tuning campaign, or paper drafting.
