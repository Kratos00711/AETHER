# P10 — Cross-phase analysis and claim ledger

**Run ID:** AETHER-P10-ANALYSIS-2026-11-29-001  
**Inputs:** completed P9 E1–E7 results, P9 run index and usage ledger.  
**Master plan:** unchanged; SHA-256 `c87ccd47477780c52edd32743353b5bfef6605b5ff6a04ac49ef70dbf0a3e9e6`.  
**Scope:** secondary analysis only. P9 raw results are not modified.

## Executive result

The registered confirmatory evidence does **not** support the central superiority/predictive claims H1–H5. H1, H2, H3, H4 and H5 fail their pre-registered decision rules. The strongest positive confirmatory finding is the lower cumulative regret of λ=0.90 forgetting versus no forgetting across the four synthetic shift regimes; the BOCPD alarm detector still records zero detections at its registered threshold. These results support a narrower paper framing around decomposition diagnostics, explicit failure boundaries, and shift adaptation—not a broad claim that TRIAGE outperforms established baselines.

## Hypothesis decision table

| Hypothesis | Result | Evidence |
|---|---|---|
| H1 — estimator accuracy | **FAIL** | EVPI RMSE tolerance fails at every M. At M=64, RMSE=0.01783; tolerance=0.01. Numerical reference uses 2,000,000 draws (SE 0.000206 raw), not an analytic EVPI oracle. |
| H2 — THINK non-inferiority | **FAIL** | P4-minus-reference mean 0.03238; one-sided 95% upper bound 0.05169 exceeds δ=0.02. THINK uses 11.76 simulations/decision vs 48 for the adaptive baselines. |
| H3 — shared allocator | **FAIL** | At N=64, global-minus-equal regret 0.03062, 95% CI [0.02524,0.03604], favouring equal split. Growth slope CI [-0.001238,0.000541] includes zero. |
| H4 — PROBE | **FAIL** | PROBE does not significantly improve T1 regret over ACT/IDS and does not meet ε=0.02 vs exact DP. Arena-N normalized reward intervals include zero. |
| H5 — CRR predictive index | **FAIL** | Held-out Spearman ρ=-0.250, 95% CI [-0.439,-0.046], below threshold 0.60. Development-only ρ=0.151; sign does not generalize. |

## E3 allocation: equal budget versus equal wall-clock

At equal simulation budget, the global heap allocator has higher normalized regret than equal split at N=16,64,256; N=4 is inconclusive. Jain simulation fairness is also lower for global allocation (approximately 0.74–0.85) than equal split (approximately 0.98). The estimated global-minus-equal slope over log2(N) is -0.000349 with 95% CI [-0.001238,0.000541], so the claimed advantage-growth pattern is not supported.

Under equal allocator-call wall-clock, global allocation has much lower decisions/s and simulations/s and higher p95 call latency. Its lower “regret per second” must not be interpreted as better decision quality in isolation: the allocator completes far fewer decisions in the same time window. The paired mean per-decision regret and reward/s are the more interpretable quality/throughput quantities. See `E3_EQUAL_WALLCLOCK_PARETO.csv`.

The E3 sample counts match the historical P5 precision-qualified design (30,30,117,40). However, the new held-out policy mix yields wider intervals at N=4 and N=16 than the historical P5 development data. Do not transfer the historical precision claim to these new P9 intervals.

### B8 exact-DP calibration

The B8-style planner was checked against exact T1 DP on 25 reachable belief states with three replicates per state. Mean exact root-action regret was 0.0390 (95% state-cluster CI [0.0181,0.0623]) at 256 simulations, 0.0387 [0.0205,0.0596] at 512, and 0.0159 [0.0046,0.0300] at 2048. This is a useful calibration check, but it is not an independent second BAMCP implementation or external validation.

## E5 predictive-index phase diagram

The 120 held-out regimes show a negative pilot-CRR association with quality-qualified savings. Average quality-qualified savings are 0.554, and 92.5% of regimes meet the per-regime non-inferiority summary rule, but CRR does not rank those savings. This means the savings mechanism may exist while CRR is a poor predictor of where it occurs.

## E6 shift handling

λ=0.90 has lower cumulative normalized regret than no forgetting in all four registered regimes; the paired Wilcoxon tests remain significant after Holm correction. Recovery status and delay now have seed-cluster bootstrap intervals. BOCPD detection success remains 0 in all four regimes at threshold 0.25; this is a negative detection result, not a tuning invitation. The oracle-known-shift reset is a privileged diagnostic, not a theoretical upper bound.

## E7 posterior sample sensitivity

The M-grid (4, 8, 16, 32, 64) shows no monotonic reduction in normalized regret as posterior sample count increases. The low-M implementation is operationally cheaper, but this study does not establish a universal optimal M or an accuracy/compute frontier beyond this synthetic setup.

## Evidence boundaries and publication implications

1. The testbed is synthetic Arena-N/T1; no external-game or real-opponent generalization claim is supported.
2. The EVPI reference is numerical, not analytic; the full noisy multi-step split-sample estimator claim remains open.
3. The one-step IDS baseline is not a multi-step optimal IDS implementation; B8 is an approximate BAMCP-style baseline with exact-DP calibration, not an independently reviewed second BAMCP implementation.
4. The equal-wall-clock allocator timing is allocator-call only; it excludes environment stepping and logging.
5. The E3 original and amendment-1 seed families were retired without result outputs. E3 amendment 2 is the only E3 confirmatory result used in this analysis; all seed-use history is retained in the usage ledger.
6. No firstness, novelty, or state-of-the-art claim is made. P11 novelty search and independent red-team review are still required.

## Files

- `results/phase10/P10_CLAIM_LEDGER.json`
- `results/phase10/E1_ESTIMATOR_PARETO.csv`
- `results/phase10/E2_THINK_PARETO.csv`
- `results/phase10/E3_EQUAL_SIMULATION_PARETO.csv`
- `results/phase10/E3_EQUAL_WALLCLOCK_PARETO.csv`
- `results/phase10/H5_HELDOUT_PHASE_DIAGRAM.csv`
- `results/phase10/E6_SHIFT_REGIME_SUMMARY.csv`
- `results/phase10/E6_RECOVERY_SEED_CLUSTER_CI.csv`
- `results/phase10/E7_POSTERIOR_MODEL_SENSITIVITY.csv`
- `docs/phase10/figures/`
