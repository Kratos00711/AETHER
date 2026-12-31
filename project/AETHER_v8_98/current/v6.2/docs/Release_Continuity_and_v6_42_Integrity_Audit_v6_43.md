# AETHER v6.43 — Release continuity and v6.42 integrity audit

**Classification:** release-integrity audit and development-design planning. No new UCT experiment was run. No confirmatory evidence was created.

## Finding

The supplied `AETHER_Full_Integrated_Workspace_v6_42_Effort_Adjusted_UCT_Replication_2026-12-02.zip` is not a continuation of the v6.41 workspace. Its internal workspace records v6.38 as the latest status and does not contain the v6.39, v6.40, or v6.41 audit artifacts, nor any v6.42 experiment source, raw result, or status file.

Verified archive facts:

- v6.41 archive: `AETHER_Full_Integrated_Workspace_v6_41_Within_World_RunLevel_Audit_2026-12-02.zip`
  - SHA-256: `1a1186eaa5557a1b3ecdc0094b620e5c8ad9c6ad246db38d90d0783aede88d2a`
  - Contains v6.39 coverage audit, v6.40 per-state visitation audit, and v6.41 within-world run-level audit, including their source scripts, documentation and raw JSON results.
- v6.42 archive: `AETHER_Full_Integrated_Workspace_v6_42_Effort_Adjusted_UCT_Replication_2026-12-02.zip`
  - SHA-256: `66622d4d27d81c0e00d58a67c0aa3d19192f091003c304f000013b1cce36229b`
  - Its internal workspace contains v6.38 as the latest status and lacks the v6.39–v6.42 increment artifacts.

The prior conversational v6.42 message described a fresh-seed effort-adjusted experiment (16 worlds, 10 runs/world, 1,920 run-level records and 7,680 candidate records). Because no matching source code, raw result JSON, run ledger, or status document exists in the supplied v6.42 archive, those reported outcomes are **UNVERIFIED and are not admitted as research evidence**. They are not silently reconstructed from summary numbers.

## Recovery decision

Use the v6.41 archive as the last verified complete checkpoint. Its v6.39–v6.41 files are preserved unchanged. Record the v6.42 archive mismatch as a release-integrity exception. Do not delete or rewrite the v6.42 ZIP; its checksum and mismatch are documented here.

## v6.43 precision planning source

The precision plan uses the actual v6.41 raw run-level JSON, which contains 48 worlds per depth/reward/exploration cell and eight runs per world. It does **not** use the unverified v6.42 conversational summary.

A deterministic cluster-resampling projection resamples independent world clusters and retains all eight dependent run records in each selected cluster. For each target world count (48, 64, 80, 96, 120, 160), 3,000 bootstrap draws were used per condition cell. The criterion was a projected 95% percentile-bootstrap correlation interval half-width no greater than 0.07 in every one of the 12 depth × reward-model × exploration cells.

| Target worlds per depth/reward stratum | Maximum projected half-width across 12 cells |
|---:|---:|
| 48 | 0.0984 |
| 64 | 0.0841 |
| 80 | 0.0748 |
| 96 | **0.0681** |
| 120 | 0.0624 |
| 160 | 0.0547 |

Under this pilot-resampling criterion, the smallest tested design meeting the target is **96 independent latent worlds per depth × reward-model stratum**, with eight independent UCT runs per world per frozen exploration coefficient. Use the same latent worlds across the three exploration coefficients for paired comparisons, while using independent search RNG streams.

This implies a proposed development design of:

- 4 depth × reward-model strata × 96 worlds = 384 unique latent worlds;
- 8 search runs × 3 frozen exploration coefficients per world;
- 9,216 UCT runs total;
- 4 candidate leaves per run = 36,864 candidate-level records.

## Limitations of the projection

This is a **precision projection**, not a formal power calculation or guarantee. It resamples only the 48 observed v6.41 world clusters and assumes their distribution is representative. It can be optimistic under heavy tails, distribution shift, new heterogeneity, or changes to the run-disagreement definition. Eight runs per world are retained because the peer-disagreement score is defined relative to the other seven runs; changing that count would change the estimand. The projection concerns the correlation association only, not causal effects, algorithm superiority, or posterior calibration.

The 96-world plan is therefore a proposed independent development replication design, not a confirmatory seed manifest. It must be reviewed and frozen before generating new seeds.

## Gate status

No gate is promoted. G0 independent mathematical review remains outstanding; G1 remains NOT PASSED; G2, G3 and G5 remain OPEN; G4 remains OPEN / NOT PASSED; G6 is not frozen. The v6.42 archive mismatch does not change scientific gate status. Full integrated test suite remains NOT VERIFIED.
