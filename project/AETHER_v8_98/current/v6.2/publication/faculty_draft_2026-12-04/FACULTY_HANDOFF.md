# AETHER — Faculty Handoff (4 December 2026)

## What exists today
AETHER is not an empty project. The workspace contains the original P0–P11/Track A research record, Track B v1–v4, a separate active v6.2 development line, implementations, experiments, raw results, preregistrations, audits and manuscript drafts.

## Recommended paper to show faculty first
**Track B v4: Multi-Step Value of Computation and Posterior-Conditioned Shared-Budget Allocation: A Preregistered Synthetic Stress Test.**

It is the strongest immediate empirical manuscript candidate because it has a frozen preregistration and completed confirmatory synthetic evaluation. The main result is deliberately bounded to its designed synthetic environment. It is not evidence of real-world generality or superiority over all published metareasoning methods.

## Headline confirmatory evidence
- G1 full-horizon planner gain: 0.2252; paired 95% bootstrap interval [0.1652, 0.2852].
- G2 estimator calibration: all four registered RMSE upper bounds below 0.025.
- G3 oracle headroom over registered equal split: 0.09809; oracle is privileged and diagnostic only.
- H2 adaptive stopping gain: 0.02897; average 2.03125 queries vs 3 fixed.
- H3 dynamic allocator vs registered equal split: 0.11791.
- H4 same reward estimand as H3 plus p95 runtime cap; dynamic p95 0.04517 ms vs 10 ms cap.
- 356 primary roots consumed once; 39 reserves unused.

## Important limitations
G4 is a restricted comparator pass. BMPS, Dynamic VOC, canonical IDS and independent BAMCP were excluded. H3's registered equal-share comparator is discrete and weaker than a pair-aware fixed-prior policy; the stronger fixed-prior comparison is exploratory. H2 fails at sufficiently high query price. H4 is not an independent replication of H3. No external benchmark has been run.

## What to tell faculty
A complete working manuscript and frozen evidence package exist for Track B v4. The active v6.2 line is still development-only and must not be confused with the completed v4 confirmatory study. Faculty review, independent reproduction, author declarations, institutional approvals and venue formatting remain.

## Files
- `TrackB_v4_Faculty_Manuscript_Draft.md`
- `audit_trackb_v4_claims.py`
- `AETHER_v7_15_Publication_Path_Decision.md`
- `AETHER_v7_16_Claim_Audit_Record.md`
- `AETHER_v7_17_Faculty_Handoff_Record.md`
