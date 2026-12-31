# AETHER v9.17 — Track B fresh pair-aware fixed-allocation comparison

**Status:** completed internal confirmatory comparison; active branch `current/v6.2`.

## Design and sample size
A 100-root, OS-entropy-seeded, non-confirmatory blinded variance-only pilot was run first. A single global random A/B label swap concealed contrast direction while preserving paired SD. Blinded paired SD: `0.0509118`. A two-sided paired-t power calculation at alpha `0.05` and 80% power selected **206 roots** to detect an absolute paired mean difference of `0.01`. This is a power-planning MDE, not a post-hoc practical-significance threshold. Pilot roots were excluded. The protocol was then frozen and hashed before confirmatory seed generation.

The confirmatory seed manifest contains 206 unique OS-entropy 63-bit seeds. They were checked against 51,531 integer seed values extracted from 2,047 JSON artifacts in the complete parent archive and against all 100 pilot seeds. No collisions were found. This is a documented JSON-artifact scan, not a claim that every possible non-JSON seed representation in every archived file was parsed.

## Primary result
AETHER adaptive allocation mean net reward: **0.549225**. Pair-aware fixed-prior mean net reward: **0.516939**. Paired mean difference (AETHER minus fixed): **+0.032286**; paired SD **0.048060**; 95% paired bootstrap percentile CI **[0.025796, 0.038888]** (10,000 resamples). Paired t statistic **9.642**, df **205**, two-sided p **2.22e-18**. The interval lower endpoint is above zero under the frozen rule.

Per-root paired differences: 65 AETHER wins, 136 ties, 5 losses. The high tie rate reflects roots on which both policies select the same projects. Both methods complete three projects and six diagnostic queries; at query cost `0.03` each, both incur cost `0.18`, so cost difference is exactly zero and does not affect the paired contrast.

## Interpretation and limits
This supports a positive AETHER-versus-pair-aware-fixed contrast on this specific Track B v4 synthetic task under the registered evaluator. It does not establish general superiority, external validity, or performance against BMPS, Dynamic VOC, or BBRL. It is not a real-world deployment result. The allocation code receives screen observations and stakes; latent quality is used only by the evaluator to calculate expected terminal reward.

## Integrity checks
Independent recomputation verified N, mean, SD, bootstrap interval, seed uniqueness, code-level information boundary, equal query counts/costs, and pilot exclusion. All checks passed. See `v9_17_independent_verification.json`.
