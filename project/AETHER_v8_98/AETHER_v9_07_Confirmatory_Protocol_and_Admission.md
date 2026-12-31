# AETHER v9.07 — Confirmatory Protocol and Admission Gate

## Outcome

v9.07 freezes the operational safeguards for confirmatory BBRL runs and implements a fail-closed pre-execution admission gate. **The confirmatory experiment batch was not launched.** The gate correctly blocks the existing GC plan because the currently bound benchmark artifact contains 30 MDPs, while the planned target is 500 MDPs, and the primary protocol's allocation scope for those 500 MDPs has not yet been confirmed.

## 16 completed tasks

1. Inspected the v9.05 four-condition GC matrix and its deterministic execution order.
2. Reopened the original GC parsed-result record to establish the observed MDP count and run metadata.
3. Revalidated all four matrix input/prior artifact bindings against their recorded SHA-256 hashes.
4. Confirmed the matrix uses the same input artifact within each matched prior pair.
5. Confirmed accurate and inaccurate prior artifacts are distinct and hash-bound.
6. Added a versioned confirmatory protocol schema.
7. Froze a 500-MDP target while explicitly leaving allocation scope unresolved pending primary-protocol confirmation.
8. Froze serial execution and one thread per condition as operational controls.
9. Added per-condition and total-batch wall-clock limits as operational safeguards, not paper-method parameters.
10. Added a constrained infrastructure-only retry policy.
11. Prohibited automatic retry after timeout, parser failure, or malformed scientific output.
12. Added exact result-admission checks for gamma, horizon, safe simulations, and trailing bytes.
13. Added explicit resource-measurement caveats and retained null for unavailable shared native work counters.
14. Added a deterministic protocol SHA-256 and atomic JSON persistence.
15. Added fail-closed matrix inspection and machine-readable admission evidence.
16. Added 19 focused tests and completed the BBRL/resource regression suite.

## Protocol and evidence

- Protocol SHA-256: `1673022c9484178a435d048b2261b7c529144b4e95db1329d7cc1dff0899d684`
- Existing plan SHA-256: `0d31a0edee4cbc1e35a01de484e8927d83b5b6a384d521841b89863228ea9c51`
- Matrix conditions: 4 (BEB/BFS3 × accurate/inaccurate prior, GC)
- Artifact bindings: 4/4 revalidated successfully
- Existing GC result: 30 MDPs, 30 reward vectors, each length 250; gamma 0.95; horizon 250; safe simulations true; zero trailing bytes
- Admission: **BLOCKED**
- Blocking reasons:
  - `500_mdp_allocation_scope_unresolved`
  - `observed_mdp_count_does_not_match_500_target`

## Validation

- v9.07 focused tests: 19 passed
- Focused BBRL/resource regression: 504 passed, 908 deselected
- `compileall`: passed
- No native confirmatory conditions launched in v9.07.
- No 500-MDP result is claimed.

## Interpretation

The v9.07 operational protocol is frozen, but scientific execution remains blocked. The 500-MDP allocation scope must be checked against the primary registered protocol/manuscript/supplement before any confirmatory run. The existing 30-MDP pilot is not silently promoted to confirmatory evidence. Resource caps in this release are execution-safety limits and are not represented as original paper parameters.

## Preserved constraints

- Active branch remains `current/v6.2`.
- P0–P11 and Track A remain frozen historical evidence.
- No upstream BBRL source or binary modified.
- No compute-normalized BEB/BFS3 comparison admitted without a shared native work counter.
