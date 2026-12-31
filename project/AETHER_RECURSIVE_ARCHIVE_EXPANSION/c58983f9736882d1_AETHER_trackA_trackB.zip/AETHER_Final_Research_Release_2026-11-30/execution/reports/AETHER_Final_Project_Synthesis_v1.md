# AETHER — final project synthesis and publication roadmap

**Date:** 30 November 2026  
**Scope:** P0–P11 / Track A v3, Track B v1–v3, and the independent Track B v4 confirmatory study.  
**Purpose:** synchronize the research record and decide how the work should be presented for publication.

## 1. Executive summary

AETHER now contains two distinct empirical stories that should not be pooled into one undifferentiated result set.

- **Track A** is a preregistered negative evaluation of the original decomposition-guided THINK/PROBE/ACT and shared-budget framework. All five original primary hypotheses failed. A bounded positive result was observed for exponential forgetting in four synthetic shift regimes. The Track A v3 manuscript is a separate, detailed draft and should remain a separate paper candidate.
- **Track B v1–v3** are historical development attempts. The first stateful testbeds did not establish the required advantage over shallow expectimax; G1 was closed no-go for those versions. Their failures remain documented and are not pooled with v4.
- **Track B v4** is a new preregistered synthetic stress test. Its confirmatory G1, G2, G3, H2, H3 and H4 criteria passed. G4 passed for the explicitly restricted comparator set. G6 passed its technical freeze and post-run integrity audit. The results establish a proof-of-mechanism for the designed complementary-parity task, not external generality.

The strongest publication strategy is **two coordinated manuscripts**, rather than forcing the negative Track A study and the deliberately constructed Track B v4 stress test into one paper with a single contribution claim.

## 2. Canonical gate ledger

| Workstream | Gate / phase | Current decision | Evidence boundary |
|---|---|---|---|
| Track A P0–P11 | E1/H1 estimator validity | Failed | Registered T1 tolerance missed at all M; RMSE 0.01783 at M=64 |
| Track A P0–P11 | E2/H2 THINK non-inferiority | Failed | 0.16892 vs 0.13654 reference regret; paired difference +0.03238 |
| Track A P0–P11 | E3/H3 global allocator | Failed | Equal split better at N=16,64,256; N=4 inconclusive |
| Track A P0–P11 | E4/H4 PROBE | Failed | Did not beat registered alternatives or exact-DP epsilon criterion |
| Track A P0–P11 | E5/H5 CRR predictive index | Failed | Spearman −0.250, 95% CI [−0.439, −0.046], vs registered +0.60 threshold |
| Track A P0–P11 | E6 forgetting | Bounded positive | λ=0.90 improved cumulative regret in all four synthetic shift regimes; BOCPD alarm 0/40 per regime |
| Track A P0–P11 | E7 sample sensitivity | No monotonic effect | Increasing posterior samples did not monotonically improve regret |
| Track B v1–v3 | Earlier G1 | Failed/no-go | Existing testbeds did not create enough multi-step necessity gap; results remain historical |
| Track B v4 | G1 | Pass | Full-horizon planner vs B1/depth-2 +0.22520; 95% CI [0.16520,0.28520] |
| Track B v4 | G2 | Pass, scoped | Four exact small-instance estimator RMSE upper bounds below 0.025 |
| Track B v4 | G3 | Pass, diagnostic | Oracle vs equal +0.09809; latent-quality oracle only |
| Track B v4 | G4 | Pass, restricted | B1, expectimax, fixed prior, equal, dynamic and oracle only; major literature baselines excluded |
| Track B v4 | G5/H2 | Pass | Adaptive vs best fixed +0.02897; fewer queries on average |
| Track B v4 | G5/H3 | Pass | Dynamic vs registered equal +0.11791; paired 95% CI [0.09809,0.13827] |
| Track B v4 | G5/H4 | Pass, qualified | Same reward estimand as H3 plus p95 timing cap; dynamic 0.04517 ms, equal 0.03269 ms |
| Track B v4 | G6 | Pass | Technical freeze + post-run integrity; 356 primary consumed once, 39 reserves untouched |

## 3. Confirmatory Track B v4 execution

The frozen v4 protocol was independently checked before execution. The 45 hash-bound inputs matched; 16 package tests passed; seed-manifest audit and development-only dry run passed; the 395-entry confirmatory ledger was initially unused. The confirmatory runner used a separate mutable execution-ledger copy so that the frozen snapshot remained intact.

The execution used all 356 registered primary roots: 64 G1, 100 G2 Monte Carlo replications, 64 G3, 64 H2, and 64 paired H3/H4 roots. There were no retired roots and no reserves were used. The 39 reserves remain unused. The final post-run audit confirms root ID/seed matches, single use, unchanged frozen source hashes and intact frozen ledger.

### 3.1 Confirmatory estimates

| Test | Main estimate | 95% interval / calibration bound | Registered decision |
|---|---:|---:|---|
| G1 full-horizon vs B1/depth-2 | +0.22520 | [0.16520, 0.28520] | Pass; exceeds +0.02 margin |
| G2 `V_BA` RMSE | 0.01016 | upper 95% 0.01120 | Pass; below 0.025 |
| G2 EVPI RMSE | 0.01016 | upper 95% 0.01120 | Pass; below 0.025 |
| G2 `R_comp(B1)` RMSE | 0.01466 | upper 95% 0.01611 | Pass; below 0.025 |
| G2 `R_total(B1)` RMSE | 0.01144 | upper 95% 0.01258 | Pass; below 0.025 |
| G3 oracle vs equal | +0.09809 | [0.07934, 0.11737] | Pass; oracle diagnostic only |
| H2 adaptive vs best fixed | +0.02897 | [0.02149, 0.03644] | Pass; adaptive avg 2.03125 vs 3 queries |
| H3 dynamic vs equal | +0.11791 | [0.09809, 0.13827] | Pass; exceeds +0.01 margin |
| H4 dynamic vs equal | +0.11791 | [0.09809, 0.13827] | Pass; same estimand as H3, both p95 under 10 ms |

H2's one-sided paired t-test against the −0.02 non-inferiority null was `t(63)=13.005`, `p=8.41×10⁻²⁰`, Holm adjusted `2.52×10⁻¹⁹`. H3/H4 one-sided tests against zero were `t(63)=11.266`, `p=4.88×10⁻¹⁷`, Holm adjusted `9.76×10⁻¹⁷`. G1's one-sided test against its +0.02 margin was `t(63)=6.800`, `p=2.23×10⁻⁹`.

**Redundant estimand note:** H4's reward endpoint is the same as H3; H4 adds end-to-end p95 runtime feasibility. This was the frozen registered design. In a future protocol, H4 should be represented as a joint operating-constraint criterion or changed to an independent time-constrained performance estimand rather than treated as a replication.

## 4. Robustness findings and caveats

The main exploratory report is `Exploratory_Robustness_Report_v1.md`.

1. **Against a stronger fixed-prior allocator:** on 2,000 roots per screen-sensitivity level, the dynamic allocator advantage ranged from +0.00631 at true screen sensitivity 0.60 to +0.04203 at 0.99; every paired bootstrap interval was positive. This is exploratory, not confirmatory.
2. **Equal-share discreteness:** the registered round-robin equal policy assigns diagnostic units `[2,2,1,1]`, completing two projects; partial pairs do not improve parity reward. Thus the headline H3 contrast is materially larger than the dynamic-vs-fixed-prior contrast. The manuscript reports both and recommends a stronger pair-aware baseline in the next preregistration.
3. **Pair-complete rotating reference:** dynamic also exceeded a rotating three-project pair-complete allocation, but that comparator randomly rotates the omitted project and is not a learned or optimized fixed policy. Do not describe it as the strongest non-adaptive method.
4. **Weight ablation:** with the same 2,000 roots, weights 0.25, 0.5, 0.75 and 1 induced the same selected project ranking and identical mean return 0.72827. This task identifies only zero versus positive weight, not the exact value 0.5.
5. **Stopping cost:** the adaptive policy wins at registered cost 0.03 and at tested costs 0.06 and 0.10, but loses to the no-query policy at cost 0.15 because it has no pre-screen skip decision. H2's confirmatory cost remains 0.03.
6. **Invalidated v2 ablation:** the initial paired v2 generator copied one latent quality/screen outcome across four projects within each root. It is quarantined and excluded. Only corrected v3 is reported.

## 5. Publication strategy

### Manuscript A — Track A negative study

Use `TrackA_Manuscript_Draft_v3.md` as the starting point. It contains the original preregistered results, post-hoc analyses clearly labelled, detailed CRR limitations and the bounded E6 forgetting result. It should not be merged into Track B v4 confirmatory estimates. The key contribution is a transparent preregistered negative evaluation and evaluation checklist, not a positive controller claim.

### Manuscript B — Track B v4 synthetic stress test

Use `TrackB_v4_Confirmatory_Manuscript_Draft_v1.md`. It documents the new benchmark, confirmatory results, limited comparator scope, and post-confirmatory robustness tests. It must retain the parity-task limitation, discrete equal-share caveat, H3/H4 estimand dependence, and fixed-prior comparisons. No superiority claim against BMPS, dynamic VOC, IDS or BAMCP is supported.

### Why two manuscripts are preferable

The studies differ in environment, hypotheses, baseline scope and direction of evidence. A single integrated article risks presenting Track B v4 as if it repaired or validated Track A. Separate papers with a short AETHER overview/cross-track synthesis maintain continuity while keeping claims and seed families distinct. A single umbrella article is possible only if a target venue and editor-facing rationale justify the scope, and it should contain two clearly separated studies.

## 6. Remaining author-owned publication tasks

The technical and drafting stages are complete. The project is **not yet submitted** and must not be labelled submission-ready until these tasks are completed:

- Independent domain-expert review of formal assumptions, implementation, and baseline fairness.
- Supervisor/coauthor review and approval of all results and text.
- Final author list, affiliations, contributions and corresponding-author details.
- Funding, conflicts, acknowledgments and final AI-use disclosure under target-venue policy.
- Institutional AI-use policy check, university IP ownership review, code/data release permissions.
- Target journal/conference selection, formatting, page limits, anonymization, artifact policy and submission dates.
- Independent clean-room reproduction by someone other than the implementer.

## 7. Release index

- Track A manuscript: `manuscript/TrackA_Manuscript_Draft_v3.md`
- Track B v4 manuscript: `manuscript/TrackB_v4_Confirmatory_Manuscript_Draft_v1.md`
- Robustness report: `reports/Exploratory_Robustness_Report_v1.md`
- Submission checklist: `reports/Submission_Readiness_Checklist.md`
- Confirmatory summary: `results/confirmatory_summary_v4.json`
- Independent statistical analysis: `results/confirmatory_analysis_v4.json`
- Post-run integrity audit: `results/postrun_integrity_audit_v4.json`
- Frozen source: separate archive `AETHER_TrackB_Redesign_v4_G1_G6_Frozen_2026-11-30.zip` (unaltered)
- Execution ledger: `seed_use_ledger_v4_execution.json`
