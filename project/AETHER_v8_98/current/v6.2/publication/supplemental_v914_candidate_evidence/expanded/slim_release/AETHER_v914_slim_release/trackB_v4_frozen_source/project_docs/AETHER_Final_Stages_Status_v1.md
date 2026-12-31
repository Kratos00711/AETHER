# AETHER final stages — completion and handoff status

**Date:** 30 November 2026  
**Decision:** Technical research stages completed for Track B v4; submission requires author/institution sign-off.

## Stage-by-stage completion

| Stage | Status | Result |
|---|---|---|
| 1. Independent freeze audit | Complete | 45 hash-bound inputs matched; 16 tests passed; 395 confirmatory ledger entries initially unused. |
| 2. Confirmatory execution | Complete | 356 registered primary roots consumed exactly once; 39 reserves unused; no retirements. |
| 3. Confirmatory statistical analysis | Complete | G1, G2, G3, H2, H3 and H4 criteria all passed under frozen criteria. |
| 4. Robustness and ablation | Complete (exploratory) | Screen-model sensitivity, fixed-prior and pair-complete references, score-weight plateau, stopping-cost sensitivity. All analyses separated from confirmatory claims. |
| 5. Research manuscript | Draft complete | Separate Track A and Track B v4 manuscripts prepared; figures and results tables included. |
| 6. Submission preparation | Partially complete | Submission checklist and release package prepared. Independent human review, author declarations, institutional AI/IP approval, venue selection, final formatting, and submission are pending. |

## Confirmatory conclusions

- G1 passed: full-horizon planner gain +0.22520 over B1/depth-2, 95% paired bootstrap interval [0.16520, 0.28520].
- G2 passed: all RMSE upper 95% bounds below 0.025; maximum decomposition closure error 0.
- G3 passed: latent-quality oracle gain +0.09809 over equal, interval [0.07934, 0.11737]; diagnostic only.
- G4 passed for the restricted comparator scope. It is a tuning/fidelity gate, not proof of superiority; BMPS, dynamic VOC, canonical IDS and independent BAMCP remain excluded.
- H2 passed: adaptive stopping gain +0.02897 over best fixed baseline, interval [0.02149, 0.03644], average 2.03125 queries vs 3.
- H3 passed: dynamic allocator gain +0.11791 over registered equal-share, interval [0.09809, 0.13827].
- H4 passed: same outcome estimand as H3 plus runtime; p95 0.04517 ms dynamic and 0.03269 ms equal, both under 10 ms.
- G6 passed: technical freeze and post-run integrity audit. All 356 primary roots consumed once; 39 reserves unused.

## Essential qualifications

1. All positive Track B v4 findings are specific to the constructed synthetic complementary-parity environment.
2. The registered equal-share method allocates diagnostic units `[2,2,1,1]`; incomplete pairs have no terminal benefit. The fixed-prior exploratory comparison narrows the dynamic-allocation advantage.
3. H4 shares H3's outcome estimand and adds a timing gate; it is not an independent reward replication.
4. The stopping policy cannot skip the pre-screen computation and loses to no computation at exploratory query cost 0.15.
5. Positive score weights {0.25,0.5,0.75,1} selected identical rankings in the corrected paired ablation; 0.5 is not uniquely identified.
6. The earlier Track A primary hypotheses all failed, and Track B v1–v3 G1 failures remain part of the history. None is erased or pooled with v4.
7. No result establishes superiority over the excluded literature algorithms or external/production validity.

## Canonical evidence locations

- Frozen source and preregistration: `AETHER_TrackB_Redesign_v4_G1_G6_Frozen_2026-11-30.zip`
- Confirmatory raw results: `execution/results/G1_checkpoint.json`, `G2_checkpoint.json`, `G3_checkpoint.json`, `G5_H2_checkpoint.json`, `G5_H3_H4_checkpoint.json`
- Confirmatory summary and statistics: `execution/results/confirmatory_summary_v4.json`, `confirmatory_analysis_v4.json`
- Post-run audit: `execution/results/postrun_integrity_audit_v4.json`
- Exploratory evidence: `execution/results/exploratory_robustness_v1.json`, `exploratory_paired_ablation_v3.json`
- Exploratory interpretation: `execution/reports/Exploratory_Robustness_Report_v1.md`
- Manuscripts: `execution/manuscript/TrackA_Manuscript_Draft_v3.md`, `TrackB_v4_Confirmatory_Manuscript_Draft_v1.md`
- Submission checklist: `execution/reports/Submission_Readiness_Checklist.md`

## Final handoff

The technical work is complete enough for a supervisor and independent domain expert to review. The corresponding author should now own the remaining publication actions. Do not alter the frozen source, thresholds, root allocation, confirmatory outputs or decision labels. Any new algorithmic comparator or environment belongs in a new preregistered study version.
