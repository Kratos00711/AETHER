# RNG resampling and diagnostic fail-closed update

**Scope:** current `current/v6.2`; synthetic development checks only. This is not a Stage 2 gate pass.

## Implemented

- `paired_cluster_bootstrap_nested_cv` now rejects implicit legacy seed use. Historical behavior remains available only through `legacy_rng_mode="historical_compatibility"`. Manifest mode requires seedless entry, role-bound roots, and shared SQLite registry bindings; it registers the point-estimate and bootstrap fold random states as a finite-width batch before handing them to nested-CV code.
- `audit_decision_stability` now rejects implicit legacy seed use. Manifest mode registers every diagnostic decision seed before passing it to the candidate action API.
- `evaluate_candidate_gap` now rejects implicit legacy seed use. Manifest mode registers exact-policy and candidate-policy decision seeds separately, rejects within-stream and cross-policy collisions, and records handoff lineage.

The historical path keeps the pre-existing deterministic seed derivation for named historical reproduction. These API checks do not enforce all experiment launchers or remove historical access from every caller.

## Validation

Focused validation: **32 passed, 3 warnings** across the bootstrap, decision-stability, regret-diagnostic and v9.44 binding/registry tests. A real v9.44 SQLite registry test confirms all 16 exact/candidate policy handoffs in an eight-episode synthetic regret fixture are registered, and a separate stability test confirms its full finite-width handoff batch is registered. Warnings were the existing pytest/anyio deprecation and two expected scikit-learn kernel-bound notices in a small BMPS fixture.

## Refreshed static launcher scan

Re-ran the corrected AST scanner after these edits: 306 Python files and 38 experiment files, with 17 direct RNG-bearing experiment sources / 51 direct RNG API calls and 24 seed-keyword handoff sources / 36 handoff calls. The scanner found zero calls in its limited direct-launch allowlist and zero parse errors. This is static evidence only; it does not mean no launcher exists and does not prove runtime reachability or bypass absence. Full machine output is source-bound in `diagnostics/launcher_seed_audit_v728_after_rng_guards_20261207.json`.

No user outcomes, confirmatory seed manifest, confirmatory seed generation, or experiment run was used.

## Remaining

P7 stays open. Other optimizer, environment, policy, bootstrap and diagnostic sources still require runtime reachability and launcher mapping. Historical/transformed namespaces, global derived-stream disjointness, cross-host registry deployment, and independent RNG review are unresolved.

Machine-readable source hashes and scope: `AETHER_RNG_RESAMPLING_DIAGNOSTIC_FAIL_CLOSED.json`.
