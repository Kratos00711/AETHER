# BMPS/depth-2 full-grid resource-only pilot (v9.51)

**Classification:** development-only resource measurement. No rewards were saved or compared; no confirmatory seeds or runs. This is not a completed canonical resource-parity result.

- Cells: 28 (4 arm counts × 7 cost points); 8 synthetic worlds per cell, 224 paired worlds total.
- Horizon 25; BMPS feature Monte Carlo 512; methods executed in isolated child processes, alternating order 4/4 within each cell (112 BMPS-first, 112 depth2-first).
- All 448 jobs completed; no method failures/timeouts. Shared smoke ceilings: 120 sec wall, 120 CPU sec, 2 GB RSS. These are observed-run safety ceilings, not approved study caps.
- Development manifest SHA-256: `d6f1ae77ea67e9978ab6bdfb8e1cfa9570265ae705a91daa7fd131d08387c390`; exact-literal inventory overlaps: 0; registered BMPS uint32 handoffs: 3435.
- BMPS weights are fixed local feature-policy weights for this online resource probe; BO training and candidate shortlist selection are excluded.
- Same local machine/software image for this sweep; resource wall time includes worker lifecycle. No cross-machine inference.

## Overall measured resources (median [95th percentile], range)

| Method | Wall seconds | CPU seconds | Peak RSS MiB | Native work (method-specific median; range) | Inference actions (median; range) |
|---|---:|---:|---:|---|---|
| bmps | 2.490 [2.750], 2.032–3.075 | 2.141 [2.375], 1.766–2.562 | 151.8, 151.2–152.3 | 24576 `bmps_posterior_arm_draws`, 1024–61440 | 15, 1–24 |
| depth2 | 2.184 [2.472], 1.858–2.883 | 2.078 [2.371], 1.734–2.812 | 150.9, 150.3–151.5 | 132 `bounded_depth2_dp_states`, 14–1300 | 3, 0–23 |

## Per-cell medians (8 worlds per cell)

Wall and CPU are seconds. Native work units differ and must not be compared as a common scalar.

| Arms | Cost | BMPS wall | Depth-2 wall | BMPS CPU | Depth-2 CPU | BMPS native work | Depth-2 native work |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 0.0001 | 2.310 | 1.934 | 1.836 | 1.828 | 22528 posterior arm draws | 70 bounded-DP states |
| 2 | 0.0003162278 | 2.241 | 1.947 | 1.914 | 1.828 | 19968 posterior arm draws | 63 bounded-DP states |
| 2 | 0.001 | 2.360 | 2.043 | 1.969 | 1.938 | 16896 posterior arm draws | 63 bounded-DP states |
| 2 | 0.003162278 | 2.380 | 2.183 | 2.109 | 2.070 | 8704 posterior arm draws | 56 bounded-DP states |
| 2 | 0.01 | 2.360 | 2.171 | 2.102 | 2.062 | 7680 posterior arm draws | 42 bounded-DP states |
| 2 | 0.03162278 | 2.316 | 2.175 | 2.109 | 2.078 | 4096 posterior arm draws | 28 bounded-DP states |
| 2 | 0.1 | 2.243 | 2.187 | 2.117 | 2.078 | 1024 posterior arm draws | 14 bounded-DP states |
| 3 | 0.0001 | 2.574 | 2.176 | 2.203 | 2.070 | 36864 posterior arm draws | 270 bounded-DP states |
| 3 | 0.0003162278 | 2.595 | 2.180 | 2.141 | 2.070 | 36864 posterior arm draws | 175.5 bounded-DP states |
| 3 | 0.001 | 2.565 | 2.171 | 2.141 | 2.070 | 36864 posterior arm draws | 189 bounded-DP states |
| 3 | 0.003162278 | 2.530 | 2.188 | 2.156 | 2.094 | 27648 posterior arm draws | 189 bounded-DP states |
| 3 | 0.01 | 2.335 | 2.166 | 2.125 | 2.078 | 13056 posterior arm draws | 108 bounded-DP states |
| 3 | 0.03162278 | 2.297 | 2.185 | 2.102 | 2.078 | 7680 posterior arm draws | 54 bounded-DP states |
| 3 | 0.1 | 2.227 | 2.172 | 2.109 | 2.086 | 2304 posterior arm draws | 27 bounded-DP states |
| 4 | 0.0001 | 2.587 | 2.162 | 2.141 | 2.086 | 49152 posterior arm draws | 220 bounded-DP states |
| 4 | 0.0003162278 | 2.572 | 2.194 | 2.148 | 2.078 | 49152 posterior arm draws | 440 bounded-DP states |
| 4 | 0.001 | 2.557 | 2.224 | 2.141 | 2.133 | 44032 posterior arm draws | 242 bounded-DP states |
| 4 | 0.003162278 | 2.594 | 2.222 | 2.156 | 2.078 | 49152 posterior arm draws | 286 bounded-DP states |
| 4 | 0.01 | 2.511 | 2.182 | 2.148 | 2.078 | 26624 posterior arm draws | 198 bounded-DP states |
| 4 | 0.03162278 | 2.499 | 2.178 | 2.188 | 2.055 | 18432 posterior arm draws | 132 bounded-DP states |
| 4 | 0.1 | 2.315 | 2.225 | 2.172 | 2.125 | 3072 posterior arm draws | 44 bounded-DP states |
| 5 | 0.0001 | 2.602 | 2.197 | 2.164 | 2.148 | 61440 posterior arm draws | 487.5 bounded-DP states |
| 5 | 0.0003162278 | 2.626 | 2.217 | 2.172 | 2.094 | 61440 posterior arm draws | 617.5 bounded-DP states |
| 5 | 0.001 | 2.666 | 2.197 | 2.203 | 2.094 | 61440 posterior arm draws | 390 bounded-DP states |
| 5 | 0.003162278 | 2.585 | 2.286 | 2.141 | 2.188 | 61440 posterior arm draws | 390 bounded-DP states |
| 5 | 0.01 | 2.550 | 2.194 | 2.180 | 2.125 | 47360 posterior arm draws | 390 bounded-DP states |
| 5 | 0.03162278 | 2.437 | 2.231 | 2.195 | 2.117 | 23040 posterior arm draws | 130 bounded-DP states |
| 5 | 0.1 | 2.254 | 2.242 | 2.078 | 2.117 | 3840 posterior arm draws | 65 bounded-DP states |

## Interpretation and gate effect

Across these fixed-weight online runs, depth-2 had lower median end-to-end wall time in all 28 cells, while measured CPU times were closer. This is a descriptive development resource profile only; it contains no reward outcomes and says nothing about which policy is better. The native counters measure unlike operations (posterior arm draws versus bounded-DP states) and must not be read as an equal-work ratio. The ~2-second worker lifecycle is included in end-to-end wall time and compresses the apparent difference in method computation time.

This does **not** establish canonical parity because BMPS BO/training and five-candidate shortlist selection are excluded; caps were smoke ceilings rather than preapproved study budgets; the run uses one machine and 8 repetitions/cell; no resource-quality curve was estimated. P8 remains open. Before confirmatory use, include full lifecycle costs, set resource caps prospectively, preserve failures/missingness, bind the actual analysis/software image under P9, and separately report equal task-computation, equal wall-clock, and quality-resource panels. No cross-machine timing claim is supported.

No confirmatory outcomes or seed manifests were created. The manifest is development-only, and exact literal-overlap checking is not a complete historical/derived-stream disjointness proof (P7 remains open).

