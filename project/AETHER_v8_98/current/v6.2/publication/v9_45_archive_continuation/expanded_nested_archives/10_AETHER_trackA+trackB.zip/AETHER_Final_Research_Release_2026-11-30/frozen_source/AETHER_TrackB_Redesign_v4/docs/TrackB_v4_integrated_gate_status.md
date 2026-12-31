# AETHER Track B v4 — integrated gate status

**Evidence class:** development-stage gate clearance and technical preregistration freeze. No confirmatory outcomes have been collected.

| Gate | Decision | Scope / interpretation |
|---|---|---|
| G1 | PASS | Full three-query metalevel planner demonstrates the preregistered multi-step gap on the complementary-diagnostic synthetic task. Not a general deep-search claim. |
| G2 | PASS | Exact small-instance calibration for the declared parity task and B1 reference policy only. |
| G3 | PASS | Privileged latent-quality oracle headroom over equal split; oracle is an upper-bound diagnostic, not deployable. |
| G4 | PASS — restricted | B1, depth-d expectimax, fixed prior allocation, equal split, posterior-conditioned dynamic allocation, and oracle. BMPS, dynamic VOC, canonical IDS, and independent BAMCP remain excluded. No proxy names are used. |
| G5 | PASS | H2/H3/H4 development criteria, multiplicity-aware planning power, common 10 ms p95 cap, and 600 s package-level workload projection pass for the v4 synthetic workload. |
| G6 | PASS — freeze only | Frozen preregistration, fresh disjoint seed manifest, one-shot ledger, development-only dry run, and hash-bound integrity snapshot. No confirmatory seed was consumed and no confirmatory outcome exists. |

## Cross-gate synchronization

- One frozen v4 gate specification governs all gate runs.
- Each gate uses the designated, non-overlapping development seed partition.
- G4 tuning roots are disjoint from held-out roots; selected settings are depth 3 and allocator blend 0.5.
- G5 power calculations use paired-root standard deviations, not standard errors; 10% reserve counts are reflected in the confirmatory seed manifest.
- Confirmatory seeds are disjoint from the 6,522 legacy seed values found in 219 old Track B JSON files and from all 1,412 v4 development seeds.
- P0–P11 and Track A source material remain read-only; old v1–v3 failures remain in the historical record.

## Remaining author-owned work

Independent domain-expert review, author/affiliation/funding/conflict declarations, institutional AI-use approval, IP and release permissions, and venue-specific formatting are not covered by these computational gates. External validation is required before broad applied claims.
