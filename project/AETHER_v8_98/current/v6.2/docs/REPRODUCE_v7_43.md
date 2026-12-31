# Reproduction and validation notes — AETHER v7.43

## Scope

This guide reproduces the engineering checks for the v7.43 workspace. It does not reproduce a scientific result or authorize confirmatory work.

## Environment used for the recorded validation

- Linux x86_64
- Python 3.13.5
- CPU-only PyTorch environment
- Dependencies from `requirements.txt`

Other operating systems, Python versions, GPU execution, and remote CI remain unverified.

## Collection and syntax checks

From `current/v6.2/`:

```bash
python -m pytest --collect-only -q
python -m compileall -q src tests tools
```

The release collected 742 tests across the active test tree and the preserved Track B v4 claim-audit module. AST parsing and JSON parsing are separately recorded in the release validation log.

## Test execution caveat

The 741-test coverage was completed in partitions: ordinary test modules in four groups, process/spawn-sensitive modules in fresh pytest processes, and the Track B v4 publication claim audit separately. Do not describe this as one uninterrupted `pytest -q` pass. Prior local runs showed late-run spawn stalls in a single pytest process. The recorded partitioned counts were 633 ordinary + 108 process/spawn-sensitive + 1 preserved publication audit test, with zero failures and one existing sklearn convergence warning.

For targeted checks, run the v7.39–v7.43 test modules individually:

```bash
python -m pytest -q tests/test_phase_trace_archive_v739.py
python -m pytest -q tests/test_instrumentation_overhead_v740.py
python -m pytest -q tests/test_comparator_fidelity_v741.py
python -m pytest -q tests/test_budget_objective_contract_v742.py
python -m pytest -q tests/test_reproducibility_package_audit_v743.py
```

Run the frozen claim consistency audit separately:

```bash
python -m pytest -q publication/faculty_draft_2026-12-04/test_trackb_v4_claim_audit.py
```

## Scientific boundary

No confirmatory seeds or experiments are included. The v6 preregistration is not frozen. G0–G6 remain unchanged. Track B v4 remains frozen and its historical claim audit is a preservation check, not new evidence.
