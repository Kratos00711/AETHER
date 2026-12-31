# P5 final engineering and development-evidence audit

**Project:** AETHER  
**Framework:** TRIAGE — Think, Probe, or Act  
**Phase:** P5 — Global shared-budget allocator  
**Status:** Engineering gate passed; development evidence recorded; confirmatory research gate not claimed  
**Authoritative protocol:** `source/TRIAGE_Master_Plan_v1.md`

## 1. Scope and non-negotiable boundaries

This audit covers the P5 allocator, the sustained equal-simulation-budget study, the separate equal-allocator-compute-time study, and the development-only precision extensions. It does not implement P6 PROBE. Frozen test seeds were not used. The preregistration is still a draft and has not been frozen; these results are not confirmatory evidence.

The old two-seed/three-tick P5 pilot is retained as a historical diagnostic only. Its results are not pooled with the sustained study. An intermediate run set with a different runner source hash is also excluded from the final aggregation; only the final homogeneous source-revision chunks under `results/phase5/dev_chunks_final/` are used.

## 2. Allocator implementation audit

The global allocator is implemented in `src/triage/planners/allocator.py` and consumes the P4 CRR-discounted THINK index rather than inventing a new cross-agent score.

- Requests are validated for unique IDs, legal actions, finite urgency, and valid deadlines.
- Minimum service is ordered by descending urgency, then earliest deadline, then stable agent ID.
- If an agent cannot receive its minimum batch, it receives a legal cached action or posterior-greedy fallback; the fallback and deadline miss are explicit in the result.
- Remaining full batches are allocated by a max-heap of CRR-discounted P4 THINK indices.
- After each dispatched batch, rollout values/counts and the P4 decomposition are refreshed and the selected agent's index is recomputed before heap reinsertion.
- Budget-constrained mode consumes every available full batch. Cost-penalised mode preserves the `index > lambda_c` stopping rule.
- Partial batches are never started. P5 returns ACT actions; PROBE and ESS fallback remain deferred to P6.

The four comparison baselines are equal split, entropy proportional, per-agent adaptive equal share/local VOC, and round robin.

## 3. Sustained equal-simulation-budget experiment

Configuration: 30 decision epochs per run; batch size 4; per-agent budget 8 simulations per epoch; 12-policy library; posterior model count 256; KG Monte Carlo samples 32. Each method uses the exact same total simulation budget at each N.

| N | Total simulations per run | Primary global/equal paired seeds | Secondary baseline paired seeds |
|---:|---:|---:|---:|
| 4 | 960 | 30 | 30 |
| 16 | 3,840 | 30 | 30 |
| 64 | 15,360 | 117 | 32 |
| 256 | 61,440 | 40 | 40 |

There are 830 method-run records in the final fixed-budget aggregate. Every run completed 30 decision epochs and passed the exact simulation-budget assertion. No duplicate `(N, seed, method)` records were found. The primary global-vs-equal-split seeds are paired exactly at every N. Secondary baselines use paired subsets where shown above.

The complete result table, per-method confidence intervals, paired bootstrap intervals, Cohen's dz, Wilcoxon tests, and Holm-adjusted p-values are in `results/phase5/PHASE5_SUSTAINED_VALIDATION_REPORT.md` and `results/phase5/P5_ALLOCATOR_SUSTAINED_RESULTS.json`.

### Primary global-vs-equal-split findings

Negative values in the report's `global minus equal split` contrast favour global allocation.

- N=4: −0.02932; paired bootstrap 95% CI [−0.09638, 0.03471]; Holm p=1. The direction favours global, but the interval is inconclusive.
- N=16: −0.04757; CI [−0.07643, −0.01884]; Holm p=0.02987.
- N=64: −0.07020; CI [−0.07683, −0.06346]; Holm p≈1.73×10⁻¹⁹.
- N=256: −0.07361; CI [−0.08055, −0.06699]; Holm p≈2.73×10⁻¹¹.

The point-estimate benefit increases monotonically across the four N values. An exploratory paired-seed bootstrap of the slope against log₂(N) estimates 0.00777 benefit per doubling, with 95% CI [−0.00216, 0.01741]. Since that interval includes zero and this trend diagnostic was not preregistered, growth of the benefit with N is directional, not established.

## 4. Pilot-based precision audit

The master plan specifies a 95% CI half-width no greater than 10% of the effect of interest. For planning, the current development calculation uses the observed paired global-minus-equal-split mean effect. This relative target becomes ill-conditioned when the estimated effect is small.

| N | Paired seeds used | Pilot-estimated total | Bootstrap precision target |
|---:|---:|---:|---|
| 4 | 30 | 16,552 | Not met |
| 16 | 30 | 1,225 | Not met |
| 64 | 117 | 117 | Met |
| 256 | 40 | 40 | Met |

N=4 and N=16 meet the plan's typical minimum of 30 but not the relative precision target. The very large sample estimates are driven by small effects relative to paired variability; collecting thousands more development seeds without first agreeing on an absolute effect margin or practical sample cap would not be a responsible silent protocol change. The plan's suggested 2% normalised-regret margin remains unconfirmed and has not been substituted for the observed-effect planning calculation.

## 5. N=64 adaptive-baseline investigation

At N=64, global minus per-agent adaptive regret is +0.00799 over 32 paired seeds, with paired bootstrap 95% CI [−0.00592, 0.02258], Cohen's dz=0.191, and Wilcoxon p=0.3595. The apparent adaptive advantage is small and not statistically reliable. At N=256 the corresponding difference is +0.00475, CI [−0.00092, 0.01028], and Wilcoxon p=0.0703 before Holm correction; it is also inconclusive.

At N=64, mean Jain simulation fairness is 0.724 for global allocation versus 0.978 for per-agent adaptive equal-share/local-VOC. This is consistent with the adaptive baseline distributing work more evenly, while the global heap concentrates compute among agents with higher estimated marginal value. The experiment does not establish that fairness caused the small regret difference; estimator noise and allocation concentration remain candidate explanations, not proven mechanisms.

## 6. Separate equal-allocator-compute-time experiment

The wall-clock experiment uses 30 paired development seeds per N and a 1.0-second target for allocator-call compute. It is intentionally reported separately from equal simulations. The timed region excludes environment stepping and logging; completed calls cannot be interrupted, so elapsed time can overshoot the target. It is therefore an equal allocator-compute-time comparison, not a claim about full end-to-end application latency.

Within that window, equal split completes substantially more decision epochs and simulations than the global heap. The full per-N means, t-based confidence intervals, paired bootstrap intervals, and paired effect sizes are in `results/phase5/P5_EQUAL_WALLCLOCK_RESULTS.json` and the sustained validation report. This is a material runtime trade-off, not a result to hide behind the equal-simulation-budget study.

## 7. Profiling and optimisation

The profiling record is `docs/phase5/PHASE5_PROFILE_REPORT.md`. In the measured local setup, the revised allocator reduced median call time from 0.3775 s to 0.1189 s at N=64 (3.17×) and from 1.2655 s to 0.4564 s at N=256 (2.77×). The comparison is indicative rather than a controlled microbenchmark because the revised version performs more complete dynamic CRR refresh work.

Optimisations include reusing the cached action when a heap entry is popped (25% fewer index/KG evaluations in the profiled cases), reducing temporary KG arrays, vectorising decomposition rollouts, and preserving dynamic CRR refresh after each allocated batch. The remaining hot spots are decomposition estimation and KG calculation; heap operations are not dominant.

## 8. Reproducibility and integrity

- Final homogeneous development chunks: `results/phase5/dev_chunks_final/`.
- Separate wall-clock chunks: `results/phase5/wallclock_chunks/`.
- Seed manifest and per-chunk SHA-256 values: `results/phase5/P5_DEV_SEED_MANIFEST.json`.
- Configuration SHA-256: recorded in each chunk and aggregate JSON.
- Source SHA-256 values for allocator, P4 policy, Arena-N, and runner: recorded in each chunk and checked for consistency in the final chunk set.
- The original run metadata did not capture a Git commit hash. Source snapshot commit `249b7049af1e274787eef06946c9716bf8d1d112` was recorded after the run and is associated with the run only because its tracked allocator, P4 policy, Arena-N, and runner file hashes match the per-run hashes; it is not misrepresented as a commit captured at execution time.
- Frozen test seeds remain untouched.

## 9. Gate assessment

**P5 engineering gate:** passed. The global heap allocator, comparison baselines, sustained development advantage measurement, exact budget enforcement, deadline fallback logging, and deterministic seed handling are implemented and regression-tested.

**Research hypothesis H3:** partially supported by development evidence, not confirmed. Global allocation significantly improves over equal split at N=16, 64, and 256 under equal simulation budgets; N=4 remains inconclusive. The benefit point estimates rise with N, but the bootstrap trend interval includes zero. Global allocation does not reliably beat per-agent adaptive equal-share/local-VOC. The equal allocator-compute-time experiment shows a substantial throughput penalty.

**Next protocol decision:** before more N=4/N=16 sampling, confirm whether to retain the relative 10%-of-observed-effect target (which implies 16,552 and 1,225 seeds) or approve a pre-specified absolute effect margin/sample cap. Do not use frozen test seeds to resolve this development-stage uncertainty.


## Approved precision and KG estimator addendum — 28 November 2026

The original relative precision rule (95% CI half-width <= 10% of observed
effect) remains unmet at N=4 and N=16. An approved secondary absolute rule
normalizes paired regret differences by the Arena-N payoff range of 7 and
requires the conservative 95% paired-bootstrap CI half-width to be <= 0.01.
The existing intervals meet this secondary rule at all N; N=4 remains
inconclusive because its interval crosses zero. Full reanalysis:
`results/phase5/P5_PRECISION_REANALYSIS.md`.

Exact-vs-Monte-Carlo KG calibration shows material noise at the historical P5
setting of batch size four and 32 MC samples (MAE 0.0494; exact best-action
agreement 74.4% in the development calibration grid). Historical P5 chunks are
unchanged and remain MC32 results. An exact-KG option is now exposed through
the allocator API for future small-batch development studies. The exact
fixed-budget P5 source/config snapshot is retained under
`archive/phase5_source_snapshot/`; the original wall-clock runner source hash
was recorded in chunks but the matching source file was not retained.


## P5 exact-KG allocator sensitivity addendum — 28 November 2026

A small paired N=4 development pilot compared MC32 against exact batch-size-four
KG on five scenario seeds per policy, four policies and eight epochs. Both
configurations preserved the exact simulation budget. The regret intervals
were wide and included zero, so no performance conclusion is justified. Exact
enumeration was approximately 33× slower for global and local-adaptive
allocation in this environment. The result supports retaining MC32 for
historical reproducibility while leaving larger MC-sample-count sensitivity
open. See `docs/phase5/P5_KG_ESTIMATOR_SENSITIVITY_REPORT.md`.
