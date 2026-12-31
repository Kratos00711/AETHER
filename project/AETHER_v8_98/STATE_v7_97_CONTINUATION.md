# AETHER continuation state — v7.97

Active line: `current/v6.2`; latest checkpoint v7.97 (batch v7.95–v7.97). Parent checkpoint v7.94.

New modules/tests/tools:
- v7.95 `bayes_rl_bbrl_endpoint_policy_v795.py`, test and `plan_bbrl_endpoints_v795.py`.
- v7.96 `bayes_rl_bbrl_cpp_conformance_v796.py`, test and `inspect_bbrl_cpp_conformance_v796.py`.
- v7.97 `bayes_rl_bbrl_differential_v797.py`, test and `run_bbrl_differential_fixture_v797.py`.

Run focused tests from `current/v6.2`: `PYTHONPATH=src pytest -q tests/test_bayes_rl_bbrl_endpoint_policy_v795.py tests/test_bayes_rl_bbrl_cpp_conformance_v796.py tests/test_bayes_rl_bbrl_differential_v797.py`.

Important: no BBRL source was acquired, no upstream C++ was audited, no native executable was built or run, and no parity is established. v7.96 is lexical-only; v7.97 is a comparison contract only. Do not promote G0–G6, launch confirmatory N=500, tune, or draft paper claims without authorization. Preserve all earlier files byte-for-byte.
