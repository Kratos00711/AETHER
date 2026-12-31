# AETHER v6.65 — Continuation State

**Date:** 2026-12-03  
**Active development line:** `current/v6.2`  
**Base:** complete v6.64 integrated workspace.

## Resume sequence
1. Read this file, `CURRENT_STATUS_v6_65.md`, `docs/review/AETHER_v6_65_BMPS_Canonical_Formula_Fidelity_Audit.md`, and `docs/review/AETHER_v6_65_BMPS_Canonical_Formula_Fidelity_Contract.json`.
2. Preserve all historical P0–P11, Track A, Track B and prior v6 evidence. Do not overwrite or reinterpret historical results.
3. BMPS VOI1, global VPI, one-hot VPI-sub, linear VOC, weight constraints, direct policy-search objective and STOP convention are formula-aligned in the independent Beta-Bernoulli multi-option scope. This is not exact author-code reproduction or general-domain canonical fidelity.
4. GP kernel, EI settings, candidate pool, initial BO design and posterior MC count remain implementation choices. Exact discrete cost vector and 5,000-episode shortlist interpretation remain unresolved.
5. The v6.65 quadrature/MC tests are unit validation only. No paper-scale or confirmatory experiments were run.
6. Keep G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.
7. Do not run paper-scale BMPS, 5M-step DQN, h=25 exact DP, confirmatory seeds or confirmatory experiments without required gate/reviewer authorization.

## Recommended next increment
Audit the remaining BMPS execution protocol and resource parity as a preflight-only design: pin exact cost-grid candidates without representing them as source facts, define reproducible BO implementation choices as a declared replication variant, resolve or bracket the 5,000-episode shortlist ambiguity, and map actual per-method resource instrumentation to the v6.64 vector ledger. Obtain independent source/reviewer resolution before paper-scale runs. No gate promotion from engineering checks.
