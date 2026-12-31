# Runtime RNG reachability in development tests

**Status:** development_test_execution_only_not_experiment_runtime_audit.

**Focused suite:** 206 passed, 1 skipped, 6 warnings on Windows / Python 3.13.

Line coverage shows which audited RNG API call statements in the listed active-branch modules ran under this development suite. It does not show which experiment launchers reach those statements during real execution, nor prove the absence of bypasses. The experiment runtime audit remains open.

| Module | Static RNG call statements | Executed in tests |
|---|---:|---:|
| `bmps_protocol.py` | 9 | 9 |
| `full_pipeline_bootstrap_v659.py` | 4 | 4 |
| `bmps_decision_stability_v924.py` | 4 | 4 |
| `bmps_rcomp_diagnostic_v923.py` | 15 | 15 |
| `rng_manifest_service_v942.py` | 2 | 2 |
| `rng_manifest_integration_v943.py` | 1 | 1 |
| `rng_manifest_bindings_v944.py` | 1 | 1 |
| `rng_handoff_registry_v944.py` | 0 | 0 |

The prior limited source scanner found 16 RNG-bearing experiment sources; 0 were imported or executed in this test run. This was a synthetic/development test run only. No confirmatory seeds or experiments were run.

Machine-readable details: `AETHER_RUNTIME_RNG_TEST_REACHABILITY.json`.
