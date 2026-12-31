# Track B execution environment

- Recorded: 2026-11-30
- Python: `3.13.5`
- Implementation: `CPython`
- Platform: `Linux-6.18.57-x86_64-with-glibc2.41`
- Project target: CPython 3.13.x (per master prompt).
- Actual interpreter: CPython 3.13.5.
- Environment lock: `reference/dependency-pins/requirements-py313.lock` and `reference/dependency-pins/pyproject.toml` are retained from the supplied project; this execution has not yet been proven to be a clean lockfile recreation.
- Test runner: pytest (version to be recorded by environment capture).
- Runtime measurements are machine-specific and must be read from saved benchmark outputs.
- No background process can be assumed to survive the end of a ChatGPT execution turn; long runs must be checkpointed and resumed explicitly.

- Focused test command on 2026-11-30: `/opt/pyvenv/bin/python -m pytest -q tests/test_arena_deep.py tests/test_confirmatory_seed_config_guard.py -p no:cacheprovider`; exit code 0, 11 passed in 0.23 s. Startup emitted a non-fatal spreadsheet warmup traceback unrelated to pytest.

- Latest focused test command on 2026-11-30: exit code 0, **14 passed** in 0.24 s; startup still emits the unrelated non-fatal spreadsheet warmup traceback.
