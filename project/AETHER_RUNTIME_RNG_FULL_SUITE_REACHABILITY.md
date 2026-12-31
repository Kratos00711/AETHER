# Full-suite RNG test reachability

**Status:** test-suite-reachability_only_not_real_experiment_execution_audit.

**Run:** 1535 passed, 15 skipped, 23 failed in 173.44 seconds (Windows / Python 3.13). Coverage was enabled.

The corrected static inventory includes 38 experiment files, 17 RNG-bearing sources, and 51 RNG API callsites. The full test suite executed at least one line in 8 of those sources and executed RNG-call lines in 6 sources; 11 of 51 RNG callsites were on executed lines.

This establishes only test-suite execution. It does not show a real experiment or confirmatory launcher reached these sources, and it does not prove that all experiment launch surfaces or bypasses were found. No confirmatory seeds or experiments were run.

| RNG-bearing source | Static callsites | Callsite lines executed in tests |
|---|---:|---:|
| `experiments/g2_plugin_estimator_calibration.py` | 3 | 0 |
| `experiments/g2_tie_robust_interval_calibration_v6_4.py` | 3 | 0 |
| `experiments/gaussian_kg_policy_development_v761.py` | 2 | 0 |
| `experiments/uct_coverage_multiplicity_sensitivity_v645.py` | 2 | 2 |
| `experiments/uct_coverage_robust_association_audit_v639.py` | 2 | 0 |
| `experiments/uct_disagreement_predictive_value_v648.py` | 4 | 0 |
| `experiments/uct_effort_adjusted_replication_analysis_v644.py` | 2 | 2 |
| `experiments/uct_hierarchical_bootstrap_v636.py` | 3 | 2 |
| `experiments/uct_metric_inference_review_v646.py` | 2 | 0 |
| `experiments/uct_nested_precision_inference_v637.py` | 3 | 0 |
| `experiments/uct_oracle_action_quality_audit_v647.py` | 2 | 0 |
| `experiments/uct_policy_observability_audit_v638.py` | 4 | 0 |
| `experiments/uct_policy_visitation_instrumentation_v640.py` | 4 | 0 |
| `experiments/uct_precision_plan_v643.py` | 2 | 2 |
| `experiments/uct_realized_return_external_outcome_v649.py` | 10 | 0 |
| `experiments/uct_within_world_runlevel_audit_v641.py` | 2 | 2 |
| `experiments/validate_bamcp_double_loop_v765.py` | 1 | 1 |

Coverage JSON: `D:\Research Paper\AETHER\CODEX Work\AETHER_FULL_RUNTIME_COVERAGE.json`.
Test log: `D:\Research Paper\AETHER\CODEX Work\AETHER_FULL_RUNTIME_COVERAGE_TESTS.log`.

The 23 failures are summarized in `AETHER_COMPLETION_LEDGER.md`; they involve Windows symlink/shell/native-toolchain and multiprocessing behavior, cp1252 decoding of a UTF-8 paper file, and frozen hash-bound historical review fixtures after authorized in-place edits.
