# AETHER v7.14 — Current Status

**Latest checkpoint:** v7.14 (4 December 2026)  
**Base:** v7.11 full workspace  
**Active branch:** `current/v6.2`

## Completed in v7.12–v7.14

- Spawn result envelope `aether.spawn-result.v1` validates SHA-256 of serialized output and canonical resource-record data before accepting worker results.
- Repeated spawn determinism fixtures pass for Bayesian greedy bandit and Exact DP on fixed development inputs.
- Seven-family lifecycle coverage registry explicitly distinguishes full protocol/episode adapters from search-call and solver-call scopes.
- Pairwise comparator eligibility preflight rejects objective, evaluation-unit, held-out-world, budget-mode, heterogeneous-native-unit and wallclock provenance mismatches unless required alignment/cost-model conditions are met.

## Validation

- New repeatability/envelope/eligibility/lifecycle tests: 10 passed.
- Existing spawn family/isolation regression: 13 passed.
- Combined targeted regression: 23 passed in 29.64 seconds.
- Python compileall passed.
- AST: 185 Python files, zero errors.
- JSON: 1,269 files, zero errors.
- Full integrated suite: not rerun for v7.14; NOT VERIFIED.

## Limitations

- Repeated-run determinism was explicitly tested only for Bayesian greedy bandit and Exact DP in this batch; it is not a blanket all-family determinism claim.
- DQN GPU/CUDA determinism remains unverified.
- Lifecycle registry describes current scopes; it does not fill missing phases or establish complete lifecycle parity.
- Eligibility preflight does not validate the scientific appropriateness of a supplied cost model.
- No confirmatory experiments, benchmark-scale runs, new confirmatory seeds, tuning campaign, independent review, or gate promotion.

Gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

See `docs/review/AETHER_v7_12_v7_14_Determinism_Lifecycle_Eligibility_Audit.md`.
