# Continuation State — v9.06

Resume from this workspace. Preserve `current/v6.2` as active; keep P0–P11 and Track A frozen.

## v9.06 additions
- `current/v6.2/src/aether_v6/bbrl_compute_accounting_v906.py`
- `current/v6.2/tests/test_bbrl_compute_accounting_v906.py`
- `external_evidence/BBRL/compute_accounting_v906/V9_06_NATIVE_COUNTER_SOURCE_AUDIT.json`
- `AETHER_v9_06_Fair_Computational_Accounting.md`
- `CURRENT_STATUS_v9_06.md`

## Validation
- 22 new tests passed.
- `PYTHONPATH=src pytest -q tests -k 'bbrl or resource_sampling or isolated_resource_harness'`: 485 passed, 908 deselected.
- compileall passed for the new module.

## Decision
External wall/CPU/sampled-RSS resource reporting is allowed with explicit measurement method and sampling caveats. Compute-normalized BEB-vs-BFS3 comparison is fail-closed/rejected because the audited native sources do not expose a common counter with shared semantics. BFS3 configured loop bounds are structural descriptors only, never observed work counts. BEB value-iteration convergence count is data-dependent.

## Next: v9.07
Freeze and validate the confirmatory execution protocol, matrix admission, resource limits, and stop/retry rules before launching bounded experiments. The planned 500-MDP protocol has not been executed.

## Outstanding scientific gaps
S3 notation ambiguity; F6 timeout; GAP-06; full confirmatory benchmark; independent reproduction; final paper.
