# BMPS depth-2 paired variance pilot analysis

**Classification:** development-only variance planning; not a confirmatory analysis.

128 paired worlds; 32 per arm count; cost=0.01; horizon=25 total actions; 128 BMPS feature draws/decision. Roots had zero exact-literal overlap with the stored archive inventory. The manifest is `7628645db5b72f373cd0d72511349e0d0a5aa1f4e2b7e05348ead381e9d9365b`; the SQLite registry recorded 1825 finite-width handoffs.

Only within-stratum paired SDs are used here; the pilot’s mean differences and superiority are not analyzed.

| Arms | Pairs | Paired SD | Conservative one-sided 95% upper SD |
|---:|---:|---:|---:|
| 2 | 32 | 0.19687 | 0.24963 |
| 3 | 32 | 0.13822 | 0.17526 |
| 4 | 32 | 0.15673 | 0.19874 |
| 5 | 32 | 0.11689 | 0.14821 |

## Sample-size sensitivity

For each stratum, two-sided paired-t noncentrality sensitivity uses the upper SD bound. Delta values are hypothetical absolute reward differences; no MDE is selected. Alpha=.0125 is an illustrative four-stratum Bonferroni allocation, not the chosen multiplicity procedure.

| Arms | Per-contrast alpha | Hypothetical delta | N, 80% power | N, 90% power |
|---:|---:|---:|---:|---:|
| 2 | 0.05 | 0.01 | 4893 | 6550 |
| 2 | 0.05 | 0.02 | 1225 | 1639 |
| 2 | 0.05 | 0.03 | 546 | 730 |
| 2 | 0.05 | 0.05 | 198 | 264 |
| 2 | 0.0125 | 0.01 | 6952 | 8904 |
| 2 | 0.0125 | 0.02 | 1741 | 2229 |
| 2 | 0.0125 | 0.03 | 776 | 993 |
| 2 | 0.0125 | 0.05 | 282 | 360 |
| 3 | 0.05 | 0.01 | 2413 | 3230 |
| 3 | 0.05 | 0.02 | 605 | 809 |
| 3 | 0.05 | 0.03 | 270 | 361 |
| 3 | 0.05 | 0.05 | 99 | 132 |
| 3 | 0.0125 | 0.01 | 3429 | 4391 |
| 3 | 0.0125 | 0.02 | 860 | 1100 |
| 3 | 0.0125 | 0.03 | 384 | 491 |
| 3 | 0.0125 | 0.05 | 141 | 179 |
| 4 | 0.05 | 0.01 | 3102 | 4153 |
| 4 | 0.05 | 0.02 | 777 | 1040 |
| 4 | 0.05 | 0.03 | 347 | 464 |
| 4 | 0.05 | 0.05 | 126 | 168 |
| 4 | 0.0125 | 0.01 | 4408 | 5645 |
| 4 | 0.0125 | 0.02 | 1105 | 1414 |
| 4 | 0.0125 | 0.03 | 493 | 630 |
| 4 | 0.0125 | 0.05 | 180 | 229 |
| 5 | 0.05 | 0.01 | 1727 | 2311 |
| 5 | 0.05 | 0.02 | 433 | 579 |
| 5 | 0.05 | 0.03 | 194 | 259 |
| 5 | 0.05 | 0.05 | 71 | 95 |
| 5 | 0.0125 | 0.01 | 2453 | 3141 |
| 5 | 0.0125 | 0.02 | 616 | 788 |
| 5 | 0.0125 | 0.03 | 276 | 352 |
| 5 | 0.0125 | 0.05 | 102 | 129 |

## Limits and next work

This covers one cost only and 32 pairs per arm count. Increase development-only roots across the planned cost conditions and examine variance stability before using any planning number. Choose a practical-effect threshold for substantive reasons and lock the multiplicity and missingness/timeout rules. The existing pilot was paired in one process; isolated method-specific resource measurement remains open. Exact-literal seed screening and same-SQLite handoff registration do not establish derived-stream or cross-host disjointness. No confirmatory seed or experiment was created/run.
