# AETHER v6.64 — Continuation State

**Date:** 2026-12-03  
**Active increment:** DQN source-fidelity and matched-resource accounting  
**Base:** complete v6.63 integrated workspace.

## Resume sequence
1. Read this file, package/root `CURRENT_STATUS_v6_64.md`, `docs/review/AETHER_v6_64_DQN_Fidelity_and_Matched_Resource_Protocol.md`, and `docs/review/AETHER_v6_64_Source_Protocol_Facts.json`.
2. Preserve all historical P0–P11, Track A, Track B, and prior v6 evidence. Do not rewrite the v6.63 DQN smoke.
3. The v6.63 DQN is a transparent vanilla replay-based variant, not exact author-code reproduction. Its new source-aligned score is posterior max mean minus accumulated computation cost; legacy latent selected-arm value remains secondary.
4. The exact discrete BMPS cost vector remains unresolved. The 5,000-episode BMPS shortlist interpretation also remains unresolved (per-candidate versus total).
5. The resource-accounting module is a contract/preflight utility tested only on synthetic records. No actual method resource panel has been populated.
6. Keep G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.
7. Do not launch 5,000,000-step DQN training, full BMPS grid, horizon-25 exact DP, confirmatory seed generation or confirmatory runs without required approvals.

## Recommended next dependency
Conduct a source-level and code-level parity audit of BMPS itself: VOI1/VPI/VPI-sub definitions, relevance function, constrained weight parameterization, GP-BO acquisition/initialization, candidate shortlist evaluation, and feature Monte Carlo error. In parallel, obtain reviewer/source resolution for the cost vector and shortlist interpretation. Do not treat v6.64 resource contracts as proof of matched resource use until actual complete resource records are captured.
