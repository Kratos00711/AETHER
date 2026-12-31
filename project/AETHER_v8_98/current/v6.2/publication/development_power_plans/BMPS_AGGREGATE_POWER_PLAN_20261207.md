# BMPS aggregate-effect power plan (2026-12-07)

**Status:** completed development-only planning sensitivity; not a frozen confirmatory analysis.

## Delegated local protocol choices

Under the project owner’s instruction to complete the comparison prerequisites, adopt these local replication choices for planning:

- Use the seven log-spaced costs from `1e-4` through `1e-1`, reconstructed from the published figure. This is a local figure-based reconstruction, not an exact vector stated in the paper.
- Use 5,000 selection episodes per shortlisted candidate as the primary operational variant; retain 5,000 pooled total across five candidates as sensitivity. Neither is represented as the uniquely author-intended interpretation.
- Candidate is the implemented bounded Bellman lookahead depth-2 policy versus the local BMPS implementation. This panel does not establish a complete THINK–PROBE–ACT algorithm or source-faithful BMPS reproduction.
- Define each arm-count primary estimand as the equal-weight mean of the seven cost-specific paired differences in posterior-expected net reward (depth-2 minus BMPS). Cost-specific contrasts are secondary/descriptive.
- Set the local minimum practically relevant difference to 0.01 absolute utility units. This is an operational project threshold carried from v9.17; the source does not establish it as a BMPS-specific scientific threshold.

## Development-only calculation

Source: v949 full-grid variance pilot, 32 paired worlds per arm-count/cost cell, 28 cells total. The calculation did not inspect pilot means or superiority outcomes. For all 28 cell variances, it uses simultaneous one-sided 95% chi-square upper bounds with Bonferroni `0.05/28`, then propagates those bounds to the equal-weight cost aggregate. Power uses a two-sided noncentral-t approximation, target 80%, conservative per-test alpha `0.0125` for four arm-count tests, and Satterthwaite degrees of freedom.

| Arms | Aggregate SD upper bound | Minimum n per cost cell for 80% | Estimated power at n=2,000/cell |
|---:|---:|---:|---:|
| 2 | 0.08508 | 821 | 0.996678 |
| 3 | 0.06837 | 530 | 0.999967 |
| 4 | 0.08218 | 771 | 0.998026 |
| 5 | 0.05835 | 388 | 1.000000 |

## Planning decision and limits

Set a planning target of **2,000 paired worlds per arm-count × cost cell** (56,000 paired worlds total), retaining the source-reported 2,000 test-episode floor. Under this sensitivity, it exceeds the 80% requirement in each arm count for the aggregate estimand. This is not a guarantee: the variance pilot is small, the MDE is a project choice rather than an independently established BMPS threshold, and the model assumes complete paired outcomes and independent cost-stratum worlds. No confirmatory roots were generated and no comparison was run.

This completes the power calculation for the stated local aggregate estimand only. Preserve this exact estimand and MDE in the final analysis lock; changing either requires recalculating power. P7, canonical P8, P9, and effective P11 remain separate gates.
