# Saved comparison analysis: BMPS development and historical Track B

**Prepared:** 2026-12-07  
**Scope:** Read-only analysis of already saved artifacts. No new seed was generated and no experiment was run. The BMPS outcome analysis is exploratory and post hoc. The archived Track B outcome is reported as a preserved historical result, not as a new execution or a general claim about AETHER.

## Executive reading

The saved BMPS pilot does **not** establish that the local depth-2 candidate is better than BMPS. Its overall equal-weight estimate is positive, but that is a post-hoc aggregate over development outcomes; each of the four arm-count intervals adjusted for the planned four-test family includes zero. Effects differ by cost, and the candidate is only a bounded local approximation. These data are useful for debugging, describing behavior, and designing the next protocol; they are not confirmatory or publication-ready superiority evidence.

The archived v9.17 Track B H2 pair-aware comparison does contain a positive saved result for that exact panel: 206 preserved roots, paired difference +0.03229, archived percentile-bootstrap 95% interval [0.02580, 0.03889]. Recomputing the paired difference from its 206 stored rows reproduces the saved mean, SD, t statistic and p value exactly. That result is distinct from BMPS, is limited to its archived task/protocol/methods, and does not close P7, P8, P9 or the remaining Stage 2 gates. It may be described in a paper only as the historical result it is, with its protocol and seed manifest, analysis, exclusions and gate status disclosed; do not merge it with BMPS or present it as independent replication.

## BMPS versus local depth-2: saved development outcomes

Source: `development_pilots/v949_bmps_fullgrid_variance/DEVELOPMENT_VARIANCE_RESULT.json`; source manifest SHA-256 `bb1c3b987766804a478a95357b53fa9ac73e5e8b886045a8c8b4717191295ffb`. The manifest has zero exact-literal overlap with the inventoried source pilot. The outcome file contains 896 paired synthetic worlds: 32 per each of 4 arm counts × 7 costs. Both methods share latent Beta worlds and per-arm potential outcomes. BMPS used 512 Monte Carlo samples per decision. Difference is depth-2 minus BMPS; positive favors depth-2. The primary saved outcome is posterior-expected net reward; latent-world net reward is secondary.

### Primary metric: posterior-expected net reward

| Arms | Equal-cost-weighted difference | Ordinary exploratory 95% interval | Four-arm Bonferroni 95% interval |
|---:|---:|---:|---:|
| 2 | +0.00029 | [-0.01888, +0.01947] | [-0.02422, +0.02480] |
| 3 | +0.00924 | [-0.00617, +0.02464] | [-0.01046, +0.02893] |
| 4 | +0.02296 | [+0.00440, +0.04152] | [-0.00079, +0.04672] |
| 5 | +0.01569 | [+0.00253, +0.02885] | [-0.00115, +0.03252] |

The four-test adjusted intervals all include zero. The arm-4/5 ordinary intervals are positive, but they do not survive that family adjustment. Overall equal-weighting all 28 cells yields +0.01205 (ordinary interval [+0.00371, +0.02038]); this should not be used as a superiority test: it is an exploratory aggregate after outcomes were inspected, and it is not the four-arm planned decision rule.

Cost-specific estimates are heterogeneous. The largest apparent gains occur at cost 0.03162278 for 4 arms (+0.14577; 28-cell adjusted interval [+0.00330, +0.28823]) and 5 arms (+0.16160; [+0.07169, +0.25150]); there are losses at other costs, including 2 arms at 0.0001 (-0.08133; adjusted interval [-0.15491, -0.00776]) and 5 arms at 0.0001 (-0.04461; [-0.08850, -0.00071]). These are post-hoc cell-wise descriptions and are not evidence of a general effect; the pattern emphasizes sensitivity to cost and arm count.

### Secondary metric and resource proxies

Latent-world net-reward arm aggregates were: 2 arms -0.00165 (four-test interval [-0.02823, +0.02492]); 3 arms +0.03699 ([+0.01014, +0.06384]); 4 arms +0.01945 ([-0.00994, +0.04884]); 5 arms -0.00130 ([-0.03266, +0.03006]). The disagreement with the posterior metric at some arm counts is a reason to retain dual-metric reporting, not to select whichever metric looks favorable.

The pilot recorded mean computation-action proxies of 14.56 for BMPS and 4.15 for depth-2; mean recorded cost spent was 0.08532 and 0.01628, respectively. These are descriptive values from this pilot, not canonical resource-parity measurements. Different native operations may have different cost, and the project still lacks approved, repeated, multi-condition resource parity evidence (P8 open).

### What this comparison does and does not show

- It compares the local BMPS implementation with a bounded two-step Bellman-lookahead candidate on synthetic paired worlds. It is not a source-exact reproduction of a published BMPS method, not a comparison against all relevant alternatives, and not a complete THINK–PROBE–ACT controller.
- A bounded horizon can incur truncation regret beyond two steps; the project’s exact-oracle checks do not remove that limitation.
- Thirty-two pairs per cell are development data. The carried MDE of 0.01 is a local planning choice, not a validated scientific relevance threshold. Variance/power planning does not establish an effect.
- Outcomes were not used in the earlier variance-only plan, but this report now inspects them. Thus this report is explicitly post-hoc and cannot be represented as preregistered confirmatory analysis.
- The pilot’s recorded resource proxies do not settle P8; canonical study caps and isolated multi-condition measurements remain needed.

## Archived Track B v9.17 H2 pair-aware comparison

Source: `v9_13_independent_scientific_audit/v9_17_trackb_pair_aware_confirmatory/CONFIRMATORY_RAW_AND_ANALYSIS.json`. The archive labels this `fresh_internal_confirmatory_trackB_pair_aware_comparison`, records 206 roots, six queries per policy at query cost 0.03, and says all rows were retained; its pilot was excluded. Protocol SHA-256: `964ac3e236fc7414d1c7c63f956b2dfac21df37e5f6a502c81ab683621551278`; seed-manifest SHA-256: `def6c4a531f787127756c4436e221cb48f7bd00621d6cec9383480ff355aee59`.

| Saved/recomputed quantity | Value |
|---|---:|
| AETHER/adaptive mean net reward (recomputed) | 0.72922536 |
| Pair-fixed mean net reward (recomputed) | 0.69693939 |
| Paired difference (adaptive − pair-fixed) | +0.03228597 |
| Paired SD | 0.04805977 |
| Paired t statistic, df=205 | 9.64196843 |
| Two-sided t p value | 2.2202 × 10⁻¹⁸ |
| Saved paired percentile-bootstrap 95% interval, 10,000 replicates | [0.02579563, 0.03888763] |

Recomputation used the archived per-root `dynamic - fixed_prior` rows. Mean, SD, t and p equal the stored scalars to displayed precision. The bootstrap interval is the archived interval; this audit did not rerun its resampling or create/use any new roots. It therefore checks arithmetic consistency, not independent reproduction of the experiment, RNG lineage, protocol implementation or analysis environment. Despite its archived “confirmatory” label, it remains scoped to the v9.17 H2 panel and cannot be pooled with the BMPS development pilot or generalized to other tasks.

## Paper use and current decision

- **BMPS pilot:** suitable for a clearly labeled development/exploratory subsection, with the synthetic task, local implementation caveats, all arm/cost heterogeneity, dual metrics, uncertainty, and post-hoc status. Do not write “AETHER outperforms BMPS” from this pilot.
- **Track B H2:** may be reported as a separate archived result if the paper reproduces the exact protocol, comparator, estimand and analysis and labels its provenance. Disclose that this was an internal historical run and that this read-only check is not independent review or replication.
- **Stage 2:** remains open and unfrozen. P7 seed lineage/disjointness and runtime/cross-host registry evidence remain blocking; canonical P2/P3 method fidelity, P8 resource parity and P9 locked run/analysis/environment bundle remain incomplete. P10 is an owner waiver, not independent review. P11 authorization remains conditional. No fresh confirmatory seeds or experiments were produced here.

**Next actions:** RNG/runner owner closes P7 with source ownership, derived-stream collision/disjointness evidence and end-to-end runtime/launcher/cross-host registry audit; methods owner closes source-fidelity/oracle/comparator scope (P2/P3); runner owner supplies canonical resource parity and locked analysis/input/dependency/environment/run bundle (P8/P9). Then re-evaluate gates and obtain effective documented P11 authorization before any new confirmatory seed generation or run.
