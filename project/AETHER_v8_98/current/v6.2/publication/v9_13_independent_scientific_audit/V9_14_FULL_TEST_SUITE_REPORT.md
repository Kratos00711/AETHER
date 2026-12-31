# v9.14 Full Test Suite Report

- Command: `CUA_DD_PYTHON_TOOL_WARM_SPREADSHEET_RUNTIME=false python -m pytest -q`
- Working directory: `current/v6.2`
- Python 3.13.5; pytest 9.0.2; NumPy 2.3.5; Linux 6.18.64
- Collected: 1,479
- Passed: 1,479
- Failed: 0
- Skipped: 0
- Warnings: 1 (scikit-learn GaussianProcessRegressor noise-level convergence warning in `test_bmps_protocol_v616.py::test_protocol_uses_disjoint_train_selection_test_partitions`)
- Runtime: 161.48 seconds
- No pytest timeout configured.

The host spreadsheet-runtime warmup was disabled for subprocesses because the default startup hook caused a subprocess-budget test to block. The test suite itself ran under the normal project Python environment. The final output is in `results/v9_14_full_test_suite_pytest.log`; machine-readable summary is in `results/v9_14_full_test_suite_summary.json`.
