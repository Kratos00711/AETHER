# P5 sustained allocator validation — development results

**Project:** AETHER  
**Framework:** TRIAGE  
**Seed role:** development only  
**Decision epochs:** 30 per run  
**Fixed-budget method-runs:** 830  
**Equal-wall-clock method-runs:** 240

Frozen test seeds were not used. The preregistration is not frozen. These are development results, not confirmatory test results.

## Equal simulation budget

Each method consumes exactly the same total simulation budget over 30 decision epochs: 960, 3,840, 15,360, and 61,440 simulations for N=4, 16, 64, and 256 respectively.
The primary global-vs-equal-split comparison uses 30, 30, 117, and 40 paired development seeds for N=4, 16, 64, and 256. Secondary baselines use 30, 30, 32, and 40 paired seeds respectively.

| N | Method | n | Mean regret (95% t CI) | Mean allocator time/run (s) | Jain fairness |
|---:|---|---:|---:|---:|---:|
| 4 | global_think_heap | 30 | 0.56307 [0.50940, 0.61674] | 0.213 | 0.839 |
| 4 | equal_split | 30 | 0.59239 [0.54676, 0.63803] | 0.018 | 0.988 |
| 4 | entropy_proportional | 30 | 0.58904 [0.54360, 0.63448] | 0.022 | 0.988 |
| 4 | per_agent_adaptive_equal_share | 30 | 0.53147 [0.49041, 0.57252] | 0.151 | 0.987 |
| 4 | round_robin | 30 | 0.60311 [0.55657, 0.64965] | 0.019 | 0.988 |
| 16 | global_think_heap | 30 | 0.68851 [0.66667, 0.71035] | 0.838 | 0.744 |
| 16 | equal_split | 30 | 0.73608 [0.70877, 0.76339] | 0.069 | 0.977 |
| 16 | entropy_proportional | 30 | 0.72283 [0.69477, 0.75089] | 0.077 | 0.976 |
| 16 | per_agent_adaptive_equal_share | 30 | 0.66461 [0.64088, 0.68834] | 0.592 | 0.978 |
| 16 | round_robin | 30 | 0.73387 [0.70627, 0.76147] | 0.069 | 0.976 |
| 64 | global_think_heap | 117 | 0.68568 [0.67990, 0.69147] | 3.298 | 0.724 |
| 64 | equal_split | 117 | 0.75588 [0.74989, 0.76187] | 0.265 | 0.977 |
| 64 | entropy_proportional | 32 | 0.74192 [0.73030, 0.75354] | 0.283 | 0.976 |
| 64 | per_agent_adaptive_equal_share | 32 | 0.67771 [0.66687, 0.68854] | 2.306 | 0.978 |
| 64 | round_robin | 32 | 0.74470 [0.73330, 0.75609] | 0.265 | 0.976 |
| 256 | global_think_heap | 40 | 0.68723 [0.68275, 0.69172] | 19.251 | 0.719 |
| 256 | equal_split | 40 | 0.76085 [0.75504, 0.76666] | 1.533 | 0.977 |
| 256 | entropy_proportional | 40 | 0.75300 [0.74686, 0.75914] | 1.663 | 0.977 |
| 256 | per_agent_adaptive_equal_share | 40 | 0.68248 [0.67768, 0.68728] | 13.075 | 0.978 |
| 256 | round_robin | 40 | 0.75648 [0.75034, 0.76262] | 1.485 | 0.977 |

### Paired global-minus-baseline effects

Negative differences favour global allocation. Intervals are paired bootstrap 95% CIs; p-values are Wilcoxon signed-rank and Holm-adjusted across the reported N × baseline family.

| N | Baseline | n paired | Difference | Paired bootstrap 95% CI | Cohen's dz | Wilcoxon p | Holm p |
|---:|---|---:|---:|---:|---:|---:|---:|
| 4 | equal_split | 30 | -0.02932 | [-0.09638, 0.03471] | -0.159 | 0.5838 | 1 |
| 4 | entropy_proportional | 30 | -0.02597 | [-0.09204, 0.03898] | -0.140 | 0.5699 | 1 |
| 4 | per_agent_adaptive_equal_share | 30 | 0.03160 | [-0.02541, 0.09174] | 0.188 | 0.4161 | 1 |
| 4 | round_robin | 30 | -0.04004 | [-0.10514, 0.02276] | -0.218 | 0.4522 | 1 |
| 16 | equal_split | 30 | -0.04757 | [-0.07643, -0.01884] | -0.578 | 0.002987 | 0.02987 |
| 16 | entropy_proportional | 30 | -0.03432 | [-0.06618, -0.00284] | -0.381 | 0.06057 | 0.4845 |
| 16 | per_agent_adaptive_equal_share | 30 | 0.02390 | [-0.00433, 0.05193] | 0.302 | 0.1191 | 0.7145 |
| 16 | round_robin | 30 | -0.04537 | [-0.07814, -0.01281] | -0.487 | 0.02479 | 0.2231 |
| 64 | equal_split | 117 | -0.07020 | [-0.07683, -0.06346] | -1.895 | 1.083e-20 | 1.733e-19 |
| 64 | entropy_proportional | 32 | -0.05623 | [-0.06890, -0.04382] | -1.508 | 1.164e-08 | 1.397e-07 |
| 64 | per_agent_adaptive_equal_share | 32 | 0.00799 | [-0.00592, 0.02258] | 0.191 | 0.3595 | 1 |
| 64 | round_robin | 32 | -0.05900 | [-0.07210, -0.04566] | -1.522 | 2.561e-08 | 2.817e-07 |
| 256 | equal_split | 40 | -0.07361 | [-0.08055, -0.06699] | -3.316 | 1.819e-12 | 2.728e-11 |
| 256 | entropy_proportional | 40 | -0.06577 | [-0.07285, -0.05873] | -2.848 | 1.819e-12 | 2.728e-11 |
| 256 | per_agent_adaptive_equal_share | 40 | 0.00475 | [-0.00092, 0.01028] | 0.258 | 0.07034 | 0.4924 |
| 256 | round_robin | 40 | -0.06924 | [-0.07617, -0.06255] | -3.068 | 1.819e-12 | 2.728e-11 |

### Pilot-based precision

The plan's target is a 95% CI half-width no larger than 10% of the effect of interest. This run's planning estimate operationalises effect of interest as the observed paired global-minus-equal-split mean; where that estimate is near zero, the relative target becomes ill-conditioned and can imply an impractically large sample.

| N | Primary paired seeds | Estimated total seeds | Target met? |
|---:|---:|---:|---|
| 4 | 30 | 16552 | no |
| 16 | 30 | 1225 | no |
| 64 | 117 | 117 | yes |
| 256 | 40 | 40 | yes |

N=4 and N=16 do not meet the relative precision target: pilot estimates are very large because their observed paired effects are small compared with paired variability. We did not silently treat 30 seeds as sufficient. A fixed practical sample cap or a pre-specified absolute effect margin would require a protocol decision before further sampling.

## N=64 adaptive-baseline investigation

At N=64, global minus per-agent adaptive regret is 0.00799 over 32 paired seeds (95% paired bootstrap CI -0.00592 to 0.02258; Cohen's dz 0.191; Wilcoxon p 0.3595). The interval includes zero: the observed small adaptive advantage is not reliable evidence of a difference.
Mean Jain simulation fairness is 0.724 for global and 0.978 for per-agent adaptive. The fairness pattern is consistent with more even coverage by the adaptive baseline, but does not establish that fairness caused its small regret difference.

## Equal allocator-compute wall-clock

This is a separate 1.0-second-per-run allocator-call experiment. Environment stepping and logging are excluded. Calls are not interruptible, so actual time may overshoot the target. Faster methods complete more decision epochs and simulations within the same target window.

| N | Method | Mean regret/decision (95% t CI) | Mean epochs | Mean simulations | Mean allocator seconds | Decisions/s |
|---:|---|---:|---:|---:|---:|---:|
| 4 | global_think_heap | 0.29496 [0.26599, 0.32393] | 134.87 | 4315.7 | 1.004 | 417.2 |
| 4 | equal_split | 0.15278 [0.14796, 0.15759] | 1627.63 | 52084.3 | 1.000 | 5043.8 |
| 16 | global_think_heap | 0.65444 [0.63384, 0.67504] | 35.77 | 4578.1 | 1.015 | 415.7 |
| 16 | equal_split | 0.35542 [0.34469, 0.36615] | 426.97 | 54651.7 | 1.001 | 5078.6 |
| 64 | global_think_heap | 0.85766 [0.83766, 0.87765] | 9.63 | 4932.3 | 1.061 | 421.9 |
| 64 | equal_split | 0.54377 [0.53591, 0.55163] | 110.43 | 56541.9 | 1.005 | 5195.0 |
| 256 | global_think_heap | 1.01268 [0.98244, 1.04292] | 2.93 | 6007.5 | 1.251 | 422.8 |
| 256 | equal_split | 0.76661 [0.75942, 0.77379] | 28.93 | 59255.5 | 1.019 | 5358.2 |

### Paired equal-wall-clock effects

| N | Measure | Global minus equal split | Paired bootstrap 95% CI | Cohen's dz | Wilcoxon p |
|---:|---|---:|---:|---:|---:|
| 4 | Mean regret/decision | 0.14218 | [0.11579, 0.17065] | 1.799 | 1.863e-09 |
| 4 | Completed epochs | -1492.76667 | [-1511.93333, -1472.39917] | -26.570 | 1.733e-06 |
| 4 | Total simulations | -47768.53333 | [-48380.82667, -47114.66667] | -26.570 | 1.733e-06 |
| 16 | Mean regret/decision | 0.29902 | [0.27595, 0.32093] | 4.684 | 1.863e-09 |
| 16 | Completed epochs | -391.20000 | [-396.03333, -385.83250] | -26.883 | 1.716e-06 |
| 16 | Total simulations | -50073.60000 | [-50692.26667, -49382.40000] | -26.883 | 1.716e-06 |
| 64 | Mean regret/decision | 0.31389 | [0.29578, 0.33237] | 5.964 | 1.863e-09 |
| 64 | Completed epochs | -100.80000 | [-102.40000, -98.96667] | -20.593 | 1.674e-06 |
| 64 | Total simulations | -51609.60000 | [-52428.80000, -50653.86667] | -20.593 | 1.674e-06 |
| 256 | Mean regret/decision | 0.24608 | [0.21820, 0.27953] | 2.809 | 1.863e-09 |
| 256 | Completed epochs | -26.00000 | [-26.46667, -25.50000] | -18.710 | 1.466e-06 |
| 256 | Total simulations | -53248.00000 | [-54203.73333, -52224.00000] | -18.710 | 1.466e-06 |

## Engineering and interpretation

- Budget-constrained global allocation spends every available full batch; cost-penalised mode retains the λ stop rule.
- Deadline misses were zero in sustained fixed-budget runs; forced fallback paths are covered by unit tests.
- Profiling after optimisation: median allocator call approximately 0.1189 s at N=64 and 0.4564 s at N=256; compare with the earlier profiling snapshot cautiously because the revised code refreshes CRR dynamically.
- Remaining N=256 profile hotspots are repeated decomposition estimation and KG calculations; heap operations are not the dominant cost.
- H3 trend diagnostic: the point-estimate benefit (equal split minus global) rises from 0.02932 at N=4 to 0.07361 at N=256; estimated slope is 0.00777 per doubling of N (paired-seed bootstrap 95% CI -0.00216 to 0.01741). The slope interval includes zero, so growth with N is directional but not statistically established.
- Global allocation does not reliably beat the per-agent adaptive baseline; this remains an important limitation of H3.
- Equal-wall-clock results expose a runtime/throughput trade-off and must not be pooled with equal-simulation results.
- No test-seed, confirmatory, first/novel, or SOTA claim is made.

## Reproduction

Run `python scripts/analyze_phase5_sustained.py` from the repository root to regenerate the aggregate JSON and this report from the immutable development and wall-clock chunk files.
