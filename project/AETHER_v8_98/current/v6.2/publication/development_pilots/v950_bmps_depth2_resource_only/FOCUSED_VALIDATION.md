# Focused development validation (2026-12-07)

Command run from `current/v6.2`:

```text
python -m pytest -q tests/test_resource_parity_panel_v945.py tests/test_isolated_lifecycle_v700.py tests/test_bmps_resource_accounting_v664.py tests/test_v944_manifest_rng_bindings.py tests/test_bmps_depth2_exact_oracle_development_v944.py
```

Result: **47 passed** in 9.28 seconds. Three warnings: one existing AnyIO/pytest deprecation and two scikit-learn Gaussian-process convergence warnings from a tiny synthetic fixture. No confirmatory code path was invoked.
