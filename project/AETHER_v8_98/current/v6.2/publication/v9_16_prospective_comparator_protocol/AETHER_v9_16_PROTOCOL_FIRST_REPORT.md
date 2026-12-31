# AETHER v9.16 — Protocol-first increment report

**Date:** 2026-12-06  
**Base archive:** v9.15 comparator-feasibility archive  
**Classification:** protocol design only; no experiments or confirmatory seeds executed.

## Actions
- Inspected the uploaded publication checklist and followed Prompt 2's protocol-first ordering.
- Inspected v9.15 comparator feasibility audit, prior prospective replication protocol, BMPS source/implementation audits, Dynamic VOC audits, and development-only comparator protocol.
- Drafted a benchmark-separated protocol candidate for Track B pair-aware allocation, BMPS-native Bernoulli metalevel evaluation, Dynamic-VOC-native MCTS evaluation, and a BBRL semi-external testbed.
- Defined primary estimands, outcomes, comparison direction, statistical procedures, resource panels, data-integrity rules, unresolved source gaps, and expected effect/correlation directions.
- Hash-bound the exact protocol candidate.

## Verification
- Protocol SHA-256: `505773821469cf0ba877f99fe938d226ba79dd8d6059f6f97b7d3e60ecf6a200`
- Confirmatory seeds generated: **No**
- Confirmatory experiments run: **No**
- Performance results / CIs created: **No**
- Historical artifacts modified: **No**
- Gate promotion: **No**

## Important blockers
The BMPS exact cost vector and shortlist interpretation remain unresolved; published DQN is absent; full-horizon exact-DP feasibility is not established. Dynamic VOC's current implementation is not the full MCTS method. Track B confirmatory sample size requires a blinded power analysis. BBRL task selection and licensing require review. The protocol is therefore a candidate, not a frozen/authorized preregistration.

## Decision requested
Review the protocol candidate and authorize the next step only after agreeing on benchmark scope and resolving the stated design choices. Per the uploaded checklist, stop here and wait for approval before S3/S1/S2/S6/S4/S5/S7 execution work.
