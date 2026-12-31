# BMPS canonical-budget resource profile v9.53 (development only)

**Scope:** full local BMPS lifecycle, one isolated run for each of 4 arm counts × 7 costs (28 cells). Rewards were discarded by the runner; this is not a performance/quality comparison.

## Result

- Completed: 28/28; failed: 0; timed out: 0.
- End-to-end wall time, seconds: median 333.55; range 38.97–1294.17; total 11615.84.
- Sampled process-tree CPU, seconds: median 326.94; range 37.86–1241.09.
- Peak process-tree RSS: median 153.8 MiB; range 152.3–154.2 MiB.
- All 28 measurements used the same local Windows machine/software fingerprints. The outer wall time includes worker startup; phase accounting is recorded in the JSON.
- Per-cell canonical workload: horizon 25; 10 BO proposals × 1,000 training episodes; 5 shortlist candidates × 5,000 validation episodes each; 2,000 test episodes; MC=3,000.
- Fixed development roots began at 1,970,000,000 and were screened against the archived explicit-literal inventory and existing development manifests. Exact overlap count: 0; this does not prove disjointness from transformed historical streams.

## Per-arm-count wall time

| Arms | Cells | Median seconds | Range seconds |
|---:|---:|---:|---:|
| 2 | 7 | 121.15 | 38.97–337.95 |
| 3 | 7 | 440.81 | 63.70–863.19 |
| 4 | 7 | 526.96 | 39.11–1294.17 |
| 5 | 7 | 427.58 | 46.98–828.40 |

## Limits and gate effect

- One observation per cell gives no repeat-based uncertainty or prospectively approved resource cap.
- Only BMPS full lifecycle was measured; there is no matched depth-2 training/shortlist lifecycle or resource-quality analysis.
- The profile does not establish resource parity, practical-effect thresholds, or scientific advantage. P8 remains OPEN.
- P7 remains open for historical/transformed ownership, complete emitted-stream disjointness and launcher/runtime integration. P9 remains open for locked dependencies/OS, clean-environment reproduction and final run/input bundle.
- No confirmatory seed generation, confirmatory run, Stage 2 freeze, or Stage 3 authorization occurred.
