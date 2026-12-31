# AETHER RNG launcher and transform review

**Scope:** current `current/v6.2` Python source under `experiments/`, `tools/`, and `src/aether_v6/`. Static AST inventory; no experiment code was launched.

**Status:** development-source review completed within the stated scope; runtime reachability, repository-wide launcher enforcement, and seed disjointness remain open.

## Scan summary

- Python files scanned: 303 (parse errors: 0).
- Experiment files: 38.
- RNG-bearing experiment sources: 17; RNG API callsites: 51.
- Explicit arithmetic/XOR seed-transform expressions: 26.
- Seed-bearing experiment sources with a main entrypoint and no explicit manifest/preflight signal in the script: 17.
- Direct-launch calls matching the scanner's limited allowlist: 0; static unguarded known-launch calls: 0.

The previous scanner reported zero experiment files because it compared Windows backslash paths to a POSIX prefix. The scanner now normalizes paths to POSIX form; a regression test covers this. The earlier zero-experiment count is invalid and superseded by this audit. The zero direct-launch count remains a limited allowlist result, not evidence that no entrypoints exist.

## RNG-bearing experiment source inventory

| Source | Source classification | RNG API sites | seed transform expressions | manifest signal in source |
|---|---|---:|---:|---|
| `experiments/g2_plugin_estimator_calibration.py` | synthetic_calibration | 3 | 0 | no |
| `experiments/g2_tie_robust_interval_calibration_v6_4.py` | synthetic_calibration | 3 | 2 | no |
| `experiments/gaussian_kg_policy_development_v761.py` | local continuation; declared development-only in source header | 2 | 0 | no |
| `experiments/uct_coverage_multiplicity_sensitivity_v645.py` | posthoc_resampling_analysis | 2 | 0 | no |
| `experiments/uct_coverage_robust_association_audit_v639.py` | posthoc_resampling_analysis | 2 | 0 | no |
| `experiments/uct_disagreement_predictive_value_v648.py` | posthoc_model_and_resampling_analysis | 4 | 3 | no |
| `experiments/uct_effort_adjusted_replication_analysis_v644.py` | posthoc_resampling_analysis | 2 | 2 | no |
| `experiments/uct_hierarchical_bootstrap_v636.py` | posthoc_resampling_analysis | 3 | 0 | no |
| `experiments/uct_metric_inference_review_v646.py` | posthoc_resampling_analysis | 2 | 3 | no |
| `experiments/uct_nested_precision_inference_v637.py` | posthoc_resampling_analysis | 3 | 0 | no |
| `experiments/uct_oracle_action_quality_audit_v647.py` | posthoc_oracle_reanalysis | 2 | 1 | no |
| `experiments/uct_policy_observability_audit_v638.py` | development_search_replay | 4 | 2 | no |
| `experiments/uct_policy_visitation_instrumentation_v640.py` | development_search_replay | 4 | 2 | no |
| `experiments/uct_precision_plan_v643.py` | posthoc_precision_planning | 2 | 2 | no |
| `experiments/uct_realized_return_external_outcome_v649.py` | development_outcome_evaluation | 10 | 6 | no |
| `experiments/uct_within_world_runlevel_audit_v641.py` | posthoc_resampling_analysis | 2 | 3 | no |
| `experiments/validate_bamcp_double_loop_v765.py` | local continuation; declared development-only in source header | 1 | 0 | no |

## Interpretation and remaining work

- All 17 RNG-bearing scripts are static candidates with a `__main__` execution path. The limited AST scan found no explicit manifest/preflight symbol in those script files. That does not classify these runs as confirmatory: source review labels most as synthetic calibration, development replay/outcome evaluation, or post-hoc analysis. One locally added Gaussian-KG script declares itself bounded development-only in its header and reports a development-only seed namespace.
- The audit records each source SHA-256, RNG API call with line/column/source expression, main-guard calls, and seed arithmetic/XOR expression in `AETHER_v8_98/current/v6.2/diagnostics/current_rng_launcher_inventory.json`.
- The test coverage run did not import or execute any of these experiment scripts. Main-guard presence is source evidence, not runtime proof.
- Next safe implementation target: migrate each reachable optimizer, environment, and resampling RNG path to named role bindings while preserving historical behavior through explicit legacy adapters. Establish reachability through controlled development invocation and audit indirect imports before changing execution paths.
- Launcher-wide fail-closed enforcement cannot be certified by this scanner because scripts may call helpers directly, use dynamic imports, external shells, notebooks, or alternate working trees. Keep it open pending complete launch-surface mapping and end-to-end negative tests.
- Arithmetic and XOR expressions must be reconciled against historical namespaces and role semantics before changing seeds; do not “fix” them by assigning new values or claiming disjointness from distinct root literals.

Machine-readable inventory: `AETHER_v8_98/current/v6.2/diagnostics/current_rng_launcher_inventory.json`.


## Seed handoff keyword scan follow-up (2026-12-07)

The v9.14 RNG review noted that scripts can pass seeds to library/evaluation functions without calling a recognized RNG API locally. Extended `audit_experiment_launchers_v728.py` to record callsites with seed-related keywords (`seed`, `seed_value`, `random_state`, `rng`, `generator`) and count those as unmanifested seed-entrypoint review signals. The current scan covers 304 Python files / 38 experiment files; it finds 17 sources with 51 direct RNG API callsites and 24 sources with 36 seed-keyword handoff callsites. Six files overlap; all 24 handoff sources have a main guard and no static manifest/preflight signal. The scanner separately reports 60 seed-dependent binary-expression sites in experiment sources; this is a broad AST signal and must not be conflated with the earlier 26 arithmetic/XOR transform-expression count.

Added regression tests for keyword seed pass-through and Python `random.Random`; **4 passed**. `random.Random(seed)` is now explicitly observed as an RNG API call. This remains static evidence only: arbitrary positional pass-through, dynamic/reflection paths, actual launch reachability, and run classification remain open. Inventory: `AETHER_v8_98/current/v6.2/diagnostics/current_rng_launcher_inventory.json`.


## v9.14 review-set crosswalk (2026-12-07)

Compared the supplied v9.14 `rng_review_v914.json` candidate sets with the corrected current AST inventory. The field `reviewed_scripts_total` is 38, but the artifact contains 5 `manual_reviews` entries and 20 automated seed-token candidates; it explicitly says other automated candidates were not re-reviewed by hand. Current v6.2 has 17 direct-RNG sources / 51 callsites and 24 keyword-handoff sources / 36 callsites (six-file overlap; 35 unique sources). Of those 35, 19 appear in the v9.14 automated list, 4 of those also have one of the v9.14 manual reviews, and one more current file is manually reviewed but absent from that automated list. Fifteen current sources appear in neither v9.14 list; 15 automated-overlap current sources lack a v9.14 manual source review; one v9.14 automated path is not present in current v6.2. These set relationships are stored with current source hashes in `publication/AETHER_v9_14_RNG_REVIEW_CROSSWALK.json` and summarized in the adjacent Markdown report.

The prior manual notes are internal, not independent validation. No script was run in this crosswalk. Runtime reachability, positional/dynamic seed flow and disjointness remain open; the counts are triage targets, not misuse findings.


## BMPS optimizer development integration (2026-12-07)

Added a development-only service that accepts caller-supplied fixed synthetic roots, verifies a canonical manifest/protocol digest, rejects repeated roots/seeds/purposes and emits named child-stream lineage. An end-to-end synthetic BMPS test now exercises the real v9.44 bindings and SQLite registry for proposal RNG, per-iteration GP `random_state`, and train/selection/test episode-seed handoffs; the focused RNG/BMPS/preflight suite passed **33 tests**. `BMPSBOVariant.seed_policy` now accurately distinguishes manifest and legacy modes.

This closes a development integration test gap only. `root_seed + iteration` remains in the legacy branch and existing launchers are not globally fail-closed. The synthetic manifest label/hash does not authenticate authorization; the SQLite registry still covers only workers sharing one supported database and manifest hash. P7 remains open.


## Active-source seed transform inventory follow-up (2026-12-07)

The newer `current/v6.2/tools/audit_seed_transform_lineage_v946.py` scans active `src/aether_v6/`, `experiments/` and `tools/` paths rather than only experiment files. It records 74 maximal seed-related transform candidates across 45 current files (11 XOR-only, one mixed, 62 arithmetic/bitwise; zero parse errors). This is a different, broader AST scope than the older 26 experiment-only arithmetic/XOR count and must not be substituted as a collision count. The machine-readable catalog includes source SHA-256, formula, operator family and seed-handoff/assignment context. Fixed transforms are deterministic and do not prove disjointness. Full interpretation and required owner actions: `AETHER_v8_98/current/v6.2/publication/AETHER_SEED_TRANSFORM_LINEAGE_RECONCILIATION_v946.md`.


## Exact owner-source crosswalk follow-up (2026-12-07)

The v9.35 candidate literal inventory was joined to the active transform-source map using exact source SHA-256: 43/45 transform files matched; two modified current sources were excluded from old-literal evidence. Contextual source/result review resolves two development examples. v6.38 and v6.40 intentionally share the same 63800000-based cluster-bootstrap seeds over the same v6.37 world/search replay; they are related analyses, not independent replication. The v6.26 calibration consumes 100–107 as development roots; an apparent historical G1 `seed=101` default is overridden in both main-path calls by 2026/2027. This is partial ownership evidence only. Remaining formulas, root-manifest ownership, runtime flow and global disjointness are still open. See `AETHER_v8_98/current/v6.2/publication/AETHER_ACTIVE_SEED_ROOT_OWNERSHIP_CROSSWALK_v946.md`.
