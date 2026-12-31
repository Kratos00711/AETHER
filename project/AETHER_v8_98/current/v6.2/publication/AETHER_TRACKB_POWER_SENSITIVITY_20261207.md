# Track B power sensitivity (2026-12-07)

**Classification:** exploratory sensitivity only; not a final power calculation or preregistration.

Source: `AETHER_v8_98/current/v6.2/publication/v9_13_independent_scientific_audit/results/corrected_G4_results.json` (SHA-256 `24c3c047c7830f8745ac6954fe783581d44075735da589b0cd6fb39c50f569b1`), 16 saved development rows. Contrast used only to characterize scale: dynamic minus pair-aware fixed-prior. Sample SD = 0.05270; one-sided 95% upper SD bound = 0.07574.

The rows come from an outcome-seen development fidelity/tuning artifact, not a blinded variance-only sample. The table uses the upper SD bound in a two-sided paired t-test noncentrality calculation. It illustrates how N changes under hypothetical effects and multiplicity adjustment; **no delta is selected and no N is approved.**

| Per-contrast alpha | Hypothetical absolute paired effect | N at 80% power | N at 90% power |
|---:|---:|---:|---:|
| 0.05 | 0.020 | 115 | 153 |
| 0.05 | 0.030 | 52 | 69 |
| 0.05 | 0.050 | 21 | 27 |
| 0.05 | 0.075 | 11 | 13 |
| 0.05 | 0.100 | 7 | 9 |
| 0.0125 | 0.020 | 164 | 208 |
| 0.0125 | 0.030 | 75 | 95 |
| 0.0125 | 0.050 | 29 | 36 |
| 0.0125 | 0.075 | 15 | 18 |
| 0.0125 | 0.100 | 10 | 12 |

The alpha 0.0125 column is an illustrative Bonferroni allocation across four strata, not the selected multiplicity procedure. For BMPS, the saved 128-episode exact-oracle-gap pilot is not the BMPS-versus-candidate contrast, so it cannot supply the final paired variance. Before confirmatory seed generation, obtain a disjoint development-only paired variance sample for each primary estimand, choose a practical-effect threshold for substantive reasons, and validate N under the final missingness/timeout and resource protocol. No confirmatory seeds or comparisons were run.
