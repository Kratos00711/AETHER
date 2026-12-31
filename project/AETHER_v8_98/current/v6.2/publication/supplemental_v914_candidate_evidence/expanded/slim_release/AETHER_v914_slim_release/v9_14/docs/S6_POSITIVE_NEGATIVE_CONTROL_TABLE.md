# S6: negative and positive control summary (reporting-level unification)

**Caveat:** Track A and Track B v4 run through different code. This table puts their reported outcomes side by side. It does not show that one evaluation pipeline detects both. Doing that remains open work.

| Study | Role | Estimand | Result (as reported by the repository) | Exact value (v9.14) |
|---|---|---|---|---|
| Track A H1 | negative control | EVPI RMSE (T1), tolerance 0.01 | 0.0178 at M = 64; fails at every M | n/a |
| Track A H2 | negative control | THINK minus 512-sim reference, margin 0.02 | +0.03238 (95% CI 0.01035 to 0.05532); upper bound 0.05169; fails | n/a |
| Track A H3 | negative control | global minus equal split | equal split lower regret at N = 16, 64, 256 (+0.0338, +0.0306, +0.0226); fails | n/a |
| Track A H4 | negative control | PROBE minus ACT (T1) | +0.0156 (95% CI -0.250 to 0.273); fails | n/a |
| Track A H5 | negative control | Spearman(CRR, savings), gate >= +0.60 | -0.250 (95% CI -0.439 to -0.046); fails | n/a |
| Track B G1 | positive control | full-horizon gain over shallow (n = 64) | +0.21995 (95% CI 0.16595 to 0.27395) | 0.2402 |
| Track B G2 | positive control | EVPI / R_comp estimation (M = 2048) | RMSE 0.00888 / 0.01301 | EVPI 0.2598, R_comp 0.2402 |
| Track B G3 | positive control | dynamic minus equal split (n = 64) | +0.10827 (95% CI 0.09005 to 0.12702) | 0.1087 |
| Track B H2 | positive control | adaptive stopping minus fixed budget 3 (n = 64) | +0.02070 (95% CI 0.01622 to 0.02517) | 0.0179 |
| Track B H3/H4 | positive control | dynamic minus equal split on diagnostic execution (same estimand) | +0.09238 (95% CI 0.07559 to 0.10916) | not computed |

The Track B estimates (n = 64 roots) agree with the exact values within sampling error. Track B's effects hold by construction, so it is a positive control for the evaluation machinery, not evidence about real-world benefit.
