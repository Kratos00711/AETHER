# AETHER current status — v8.04

Active branch: `current/v6.2`. Latest engineering batch: v8.01–v8.04.

- v8.01: versioned request/response envelope, deterministic request digest, case-set digest verification, method routing, response binding, exact case identity completeness.
- v8.02: extended semantic consistency checks for finite metrics, nonnegative regret, discount-factor domain, resource budgets, action distributions, SBOSS posterior rows, and BFS3/FSSS value-bound ordering.
- v8.03: paired case/seed/budget alignment, duplicate and missing-pair rejection, deterministic pair digest, seeded paired-bootstrap interval, and exact two-sided sign test with ties reported separately.
- v8.04: content-addressed evidence ledger, provenance-class restrictions, source/binary pinning plus execution attestation for native evidence, tamper verification, and explicit non-parity claims.

Validation: 29 new-batch tests passed; complete focused BBRL test selection: 115 passed in 3.03s. All new Python files passed AST parsing; all new JSON files parsed; all four CLI `--help` smoke checks passed. Full repository suite not run.

Preservation: 4210 parent archive files checked; missing 0; modified 0. New authored files: 19.

Evidence limits: tests are synthetic/local fixtures. No upstream BBRL source was acquired, no native binary was executed, no algorithm parity was established, no confirmatory experiment was run, and no gate was promoted.

Research gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
