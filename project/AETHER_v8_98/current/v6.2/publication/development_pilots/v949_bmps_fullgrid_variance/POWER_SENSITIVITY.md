# BMPS full-grid development variance and power sensitivity

**Classification:** development-only, variance planning; not a confirmatory design.

Pilot: 896 paired worlds, n=32 per cell, MC512, h=25, 4 arm counts × 7 costs. Pilot manifest `bb1c3b987766804a478a95357b53fa9ac73e5e8b886045a8c8b4717191295ffb`; the runner registered 13613 uint32 handoffs. Exact-literal overlap against the archived candidate inventory: 0.

Planning MDE = 0.01, carried forward from the existing v9.17 normalized-reward power design. This is a sample-size planning value, not a substantive acceptance threshold. Family alpha .05, illustrative Holm worst-case per-stratum alpha .0125, target power 80%. N uses the one-sided 95% upper SD bound from each 32-pair cell and paired-t noncentrality.

| Arms | Cost | n | Paired SD | Upper 95% SD | N for MDE .01 | Planned N floor (max of 2000 and N) |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 0.0001 | 32 | 0.1218 | 0.1544 | 2662 | 2662 |
| 2 | 0.0003162278 | 32 | 0.1717 | 0.2177 | 5290 | 5290 |
| 2 | 0.001 | 32 | 0.1371 | 0.1738 | 3373 | 3373 |
| 2 | 0.003162278 | 32 | 0.1287 | 0.1632 | 2973 | 2973 |
| 2 | 0.01 | 32 | 0.1831 | 0.2322 | 6015 | 6015 |
| 2 | 0.03162278 | 32 | 0.1665 | 0.2112 | 4976 | 4976 |
| 2 | 0.1 | 32 | 0.0845 | 0.1071 | 1284 | 2000 |
| 3 | 0.0001 | 32 | 0.1157 | 0.1467 | 2404 | 2404 |
| 3 | 0.0003162278 | 32 | 0.1137 | 0.1442 | 2323 | 2323 |
| 3 | 0.001 | 32 | 0.1451 | 0.1840 | 3780 | 3780 |
| 3 | 0.003162278 | 32 | 0.0749 | 0.0949 | 1009 | 2000 |
| 3 | 0.01 | 32 | 0.1266 | 0.1606 | 2879 | 2879 |
| 3 | 0.03162278 | 32 | 0.1373 | 0.1741 | 3385 | 3385 |
| 3 | 0.1 | 32 | 0.0879 | 0.1114 | 1388 | 2000 |
| 4 | 0.0001 | 32 | 0.1002 | 0.1270 | 1802 | 2000 |
| 4 | 0.0003162278 | 32 | 0.1210 | 0.1535 | 2630 | 2630 |
| 4 | 0.001 | 32 | 0.1107 | 0.1403 | 2200 | 2200 |
| 4 | 0.003162278 | 32 | 0.1233 | 0.1563 | 2728 | 2728 |
| 4 | 0.01 | 32 | 0.1090 | 0.1382 | 2133 | 2133 |
| 4 | 0.03162278 | 32 | 0.2358 | 0.2990 | 9973 | 9973 |
| 4 | 0.1 | 32 | 0.1362 | 0.1727 | 3329 | 3329 |
| 5 | 0.0001 | 32 | 0.0727 | 0.0921 | 950 | 2000 |
| 5 | 0.0003162278 | 32 | 0.1076 | 0.1365 | 2081 | 2081 |
| 5 | 0.001 | 32 | 0.0780 | 0.0989 | 1095 | 2000 |
| 5 | 0.003162278 | 32 | 0.0647 | 0.0821 | 755 | 2000 |
| 5 | 0.01 | 32 | 0.0923 | 0.1171 | 1532 | 2000 |
| 5 | 0.03162278 | 32 | 0.1488 | 0.1887 | 3974 | 3974 |
| 5 | 0.1 | 32 | 0.1088 | 0.1379 | 2126 | 2126 |

Maximum power-based N across cells: **9973**; max with source-reported 2,000 floor: **9973 per k/cost condition**. This recommendation is only a conservative planning sensitivity; 32-root variance precision is limited and no final confirmatory N is frozen. Re-run or extend development variance estimation if a different MDE/multiplicity rule is selected.

Limitations: no method means or superiority tests were analyzed; this does not establish resource parity; exact root literals are screened but transformed historical disjointness remains open; power planning cannot be called independent/statistical review. No confirmatory seeds or runs.
