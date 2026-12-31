# AETHER v6.66 — Current Status

**Increment:** BMPS execution protocol and resource-parity preflight.
**Date:** 3 December 2026.
**Base:** complete v6.65 integrated workspace.

## Deliverables
- `src/aether_v6/bmps_execution_preflight_v666.py`: non-executing workload and protocol manifest; explicit seven-point proposed cost grid; two shortlist interpretation scenarios; reproducible BO variant.
- `src/aether_v6/bmps_protocol.py`: declared BO settings serialized into results; shortlist budget mode supports per-candidate and pooled-total equal allocation; selection seed manifest hash recorded.
- `src/aether_v6/bmps_resource_accounting_v664.py`: exact test-seed and evaluation-world manifest SHA-256 parity required for eligibility.
- `tests/test_bmps_execution_preflight_v666.py` and updated resource-accounting tests.
- `docs/review/AETHER_v6_66_BMPS_Execution_and_Resource_Parity_Preflight.md` and machine-readable contract.
- Updated master plan, baseline fidelity contract and gate ledger.

## Findings
- 5,000 shortlist episodes per candidate implies 25,000 candidate-episode evaluations across five candidates; pooled-total equal allocation implies 1,000 per candidate and 5,000 total. The paper wording is unresolved; both variants are retained.
- The active GP/EI settings are now a reproducible AETHER variant, not claimed as author settings.
- Seven-point log cost grid is proposed only, not source-exact or frozen.
- Resource parity now checks exact test seed and evaluation-world manifest identities; no real method vectors exist yet.
- Nominal workload across 28 conditions: 1,036,000 episodes (per-candidate interpretation) versus 476,000 (pooled-total interpretation).

## Validation
Targeted BMPS, protocol, execution-preflight and resource-accounting suite: **56 passed**, one existing scikit-learn GP noise-level convergence warning. Python AST compilation and all workspace JSON parsing passed. Full integrated suite NOT RUN / NOT VERIFIED.

## Not performed
No paper-scale BMPS, 5M-step DQN, h=25 exact-DP sweep, matched-resource benchmark, confirmatory seed generation or confirmatory experiment. No gate promotion.

## Gate state — unchanged
G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.
