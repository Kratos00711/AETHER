# AETHER v9.17 — Track B pair-aware fixed-allocation confirmatory protocol

**Status:** FROZEN FOR INTERNAL CONFIRMATORY EXECUTION; user authorized execution on 2026-12-06.
**Active line:** `current/v6.2`
**Parent:** v9.16 prospective comparator protocol candidate.

## Primary comparison
AETHER adaptive allocation versus pair-aware fixed-prior allocation on the unchanged Track B v4 four-project shared-query task. The fixed comparator selects the three projects with highest prior stake-weighted value before screen observations; with the registered equal priors and stakes `(1.0, 1.1, 0.9, 1.2)`, the selected set is `{0,1,3}`. AETHER selects three projects from policy-visible screen observations and stakes. Both methods complete both diagnostics for each selected project, so the registered query-cost term is equal and cancels in the paired contrast.

## Estimand and outcome
Independent unit: one fresh root. Primary paired contrast: `Delta = R_AETHER - R_pair_fixed`. For each completed project, evaluator expected terminal parity accuracy is `0.5 + 0.5*(2q-1)^2`, where `q=0.99` for latent high-quality and `q=0.51` for latent low-quality projects; uncompleted projects receive chance accuracy `0.5`. Project rewards are stake-weighted and normalized by total stake. Subtract the registered cost for six diagnostic queries. Since both methods complete three projects and perform six diagnostics, cost is identical and cancels exactly in `Delta`; the absolute net reward is still defined with this cost. Latent quality is evaluator-only and never enters either policy's allocation decision.

## Sample size and power
A 100-root, OS-entropy-seeded, non-confirmatory blinded variance-only pilot was run on disjoint roots. A single global random A/B label swap concealed contrast direction while preserving paired SD. Blinded paired SD: `0.05091177310443693`. Planning target: detect an absolute paired mean difference of `0.01` with two-sided alpha `0.05` and 80% power using the noncentral-t paired-test calculation. Required N: **206 independent roots**. The 0.01 value is a design MDE for power planning, not a post-hoc practical-significance threshold; all estimates and intervals will be reported without thresholding. Pilot roots are excluded from confirmatory analysis.

## Analysis
Primary estimate: mean paired difference. Primary interval: two-sided 95% percentile paired bootstrap, 10,000 resamples. Paired two-sided t-test is sensitivity analysis. Report raw paired differences, sample SD, per-arm means, and all failures. Superiority is supported only if the 95% CI lower endpoint is strictly above zero. No interim peeking or sample-size extension.

## Randomization and integrity
Generate 206 fresh OS-entropy 63-bit root seeds only after this protocol is written. Seeds must be unique and disjoint from all integer seed fields extracted from 2,047 JSON artifacts in the v9.17 parent archive (51,531 archived seed integers) and from all 100 pilot seeds. Save and hash the seed manifest before execution. Preserve all rows and script/environment fingerprints.

## Scope limits
This is an internal confirmatory comparison on Track B v4 only. It does not establish external validity or superiority over BMPS, Dynamic VOC, or BBRL. No other panel is included.
