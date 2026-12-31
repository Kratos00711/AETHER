# Exploratory BMPS vs depth-2 comparison

**Classification:** exploratory analysis of saved development outcomes only. No new seeds or runs were created. These results are not confirmatory and do not establish superiority.

- Paired synthetic worlds: 896 (32 per cell; 4 arm counts × 7 costs).
- Source manifest SHA-256: `bb1c3b987766804a478a95357b53fa9ac73e5e8b886045a8c8b4717191295ffb`; exact-literal overlap in the source pilot: 0.
- Methods: local BMPS feature-linear policy vs bounded Bellman lookahead depth-2; shared latent Beta world and per-arm potential outcomes.
- Primary outcome for this local protocol: posterior-expected net reward. Secondary: latent-world net reward.
- Differences are depth-2 minus BMPS; positive values favor the local depth-2 candidate.
- Intervals below are exploratory paired-t intervals. Cell intervals are shown both pointwise and Bonferroni-adjusted across 28 cells; arm aggregates are equal-weight means across costs with four-test Bonferroni intervals.

## Arm-count primary aggregates: posterior-expected net reward

| Arms | Estimate | Pointwise 95% interval | Four-test Bonferroni 95% interval | Paired SD by cost stratum (n=32 each) |
|---:|---:|---:|---:|---|
| 2 | +0.00029 | [-0.01888, +0.01947] | [-0.02422, +0.02480] | -0.0813, +0.0130, +0.0031, -0.0175, +0.0534, +0.0096, +0.0219 |
| 3 | +0.00924 | [-0.00617, +0.02464] | [-0.01046, +0.02893] | -0.0406, -0.0131, +0.0411, -0.0135, +0.0221, +0.0613, +0.0073 |
| 4 | +0.02296 | [+0.00440, +0.04152] | [-0.00079, +0.04672] | -0.0353, -0.0152, -0.0219, +0.0056, +0.0442, +0.1458, +0.0375 |
| 5 | +0.01569 | [+0.00253, +0.02885] | [-0.00115, +0.03252] | -0.0446, -0.0156, -0.0009, -0.0216, +0.0361, +0.1616, -0.0052 |

## Cost-by-arm results: posterior-expected net reward

| Arms | Cost | Mean difference | Paired SD | Pointwise 95% interval | 28-cell Bonferroni 95% interval | Wins / losses / ties |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 0.0001 | -0.08133 | 0.12178 | [-0.12524, -0.03743] | [-0.15491, -0.00776] | 10 / 22 / 0 |
| 2 | 0.0003162278 | +0.01302 | 0.17172 | [-0.04889, +0.07493] | [-0.09073, +0.11676] | 15 / 17 / 0 |
| 2 | 0.001 | +0.00309 | 0.13708 | [-0.04633, +0.05251] | [-0.07973, +0.08591] | 14 / 18 / 0 |
| 2 | 0.003162278 | -0.01753 | 0.12869 | [-0.06393, +0.02887] | [-0.09528, +0.06022] | 10 / 22 / 0 |
| 2 | 0.01 | +0.05338 | 0.18311 | [-0.01264, +0.11939] | [-0.05725, +0.16400] | 18 / 14 / 0 |
| 2 | 0.03162278 | +0.00956 | 0.16653 | [-0.05048, +0.06960] | [-0.09105, +0.11017] | 14 / 18 / 0 |
| 2 | 0.1 | +0.02187 | 0.08450 | [-0.00859, +0.05234] | [-0.02918, +0.07293] | 17 / 15 / 0 |
| 3 | 0.0001 | -0.04060 | 0.11571 | [-0.08232, +0.00112] | [-0.11051, +0.02931] | 12 / 20 / 0 |
| 3 | 0.0003162278 | -0.01309 | 0.11374 | [-0.05409, +0.02792] | [-0.08180, +0.05563] | 15 / 17 / 0 |
| 3 | 0.001 | +0.04111 | 0.14512 | [-0.01122, +0.09343] | [-0.04657, +0.12878] | 17 / 15 / 0 |
| 3 | 0.003162278 | -0.01351 | 0.07487 | [-0.04051, +0.01348] | [-0.05875, +0.03172] | 12 / 20 / 0 |
| 3 | 0.01 | +0.02212 | 0.12664 | [-0.02353, +0.06778] | [-0.05438, +0.09863] | 16 / 16 / 0 |
| 3 | 0.03162278 | +0.06133 | 0.13734 | [+0.01181, +0.11084] | [-0.02165, +0.14430] | 24 / 8 / 0 |
| 3 | 0.1 | +0.00729 | 0.08788 | [-0.02439, +0.03898] | [-0.04580, +0.06038] | 17 / 15 / 0 |
| 4 | 0.0001 | -0.03526 | 0.10015 | [-0.07137, +0.00085] | [-0.09577, +0.02525] | 10 / 22 / 0 |
| 4 | 0.0003162278 | -0.01519 | 0.12104 | [-0.05883, +0.02845] | [-0.08831, +0.05794] | 12 / 20 / 0 |
| 4 | 0.001 | -0.02190 | 0.11068 | [-0.06180, +0.01801] | [-0.08876, +0.04497] | 12 / 20 / 0 |
| 4 | 0.003162278 | +0.00560 | 0.12327 | [-0.03884, +0.05005] | [-0.06887, +0.08008] | 14 / 18 / 0 |
| 4 | 0.01 | +0.04422 | 0.10897 | [+0.00493, +0.08351] | [-0.02162, +0.11005] | 17 / 14 / 1 |
| 4 | 0.03162278 | +0.14577 | 0.23581 | [+0.06075, +0.23078] | [+0.00330, +0.28823] | 27 / 5 / 0 |
| 4 | 0.1 | +0.03750 | 0.13619 | [-0.01160, +0.08660] | [-0.04478, +0.11978] | 15 / 17 / 0 |
| 5 | 0.0001 | -0.04461 | 0.07265 | [-0.07080, -0.01841] | [-0.08850, -0.00071] | 9 / 23 / 0 |
| 5 | 0.0003162278 | -0.01556 | 0.10764 | [-0.05437, +0.02324] | [-0.08059, +0.04947] | 12 / 20 / 0 |
| 5 | 0.001 | -0.00094 | 0.07802 | [-0.02907, +0.02720] | [-0.04807, +0.04620] | 15 / 17 / 0 |
| 5 | 0.003162278 | -0.02161 | 0.06473 | [-0.04495, +0.00173] | [-0.06072, +0.01750] | 11 / 21 / 0 |
| 5 | 0.01 | +0.03613 | 0.09234 | [+0.00284, +0.06942] | [-0.01965, +0.09192] | 14 / 16 / 2 |
| 5 | 0.03162278 | +0.16160 | 0.14881 | [+0.10795, +0.21525] | [+0.07169, +0.25150] | 30 / 2 / 0 |
| 5 | 0.1 | -0.00521 | 0.10879 | [-0.04443, +0.03402] | [-0.07094, +0.06052] | 11 / 21 / 0 |

## Latent-world net reward (secondary)

| Arms | Equal-weight mean difference over costs | Pointwise 95% interval | Four-test Bonferroni 95% interval |
|---:|---:|---:|---:|
| 2 | -0.00165 | [-0.02233, +0.01902] | [-0.02823, +0.02492] |
| 3 | +0.03699 | [+0.01606, +0.05792] | [+0.01014, +0.06384] |
| 4 | +0.01945 | [-0.00346, +0.04236] | [-0.00994, +0.04884] |
| 5 | -0.00130 | [-0.02578, +0.02318] | [-0.03266, +0.03006] |

## Resource-use proxies recorded in the outcome pilot

| Method | Mean computation actions | Median | Range | Mean cost spent |
|---|---:|---:|---:|---:|
| BMPS | 14.56 | 16 | 1–24 | 0.08532 |
| Depth-2 | 4.15 | 3 | 0–23 | 0.01628 |

## Reading this result

The arm-count rows are equal-weight aggregates over the seven cost conditions, matching the delegated local planning estimand. Cost-specific intervals are post-hoc descriptive and are not a new preregistered family of tests. The local 0.01 MDE is a planning choice; the pilot does not validate it as a scientifically meaningful threshold.

The posterior metric evaluates the posterior-selected arm’s expected reward minus computation costs. The latent-world metric uses the same simulated worlds but evaluates the selected arm against its latent mean; it is secondary and can disagree with the posterior metric. The depth-2 policy is a bounded local approximation; it is not a full THINK–PROBE–ACT controller. BMPS uses 512 Monte Carlo samples per decision in this pilot, and the project’s separate stability audit found that this budget does not guarantee stable actions.

Do not interpret this as confirmatory evidence, a publication-ready superiority result, an exact BMPS paper reproduction, or a comparison against all relevant alternatives. The v9.17 Track B result is a separate historical task and is summarized separately in the prerequisite dossier.
