# P9 — Full confirmatory experiment map

The exact operational definitions, sample sizes, thresholds, seed lists, and
statistical procedures are in `prereg/prereg_v1.md` and
`prereg/seed_manifest_test.json`. This file is a navigational summary.

| ID | Main question | Runner | Raw result |
|---|---|---|---|
| E1 | Does the T1 one-step EVPI estimator meet its frozen error tolerance, and how do rollouts/CRN affect estimator behaviour? | `scripts/run_phase9_e1_estimators.py` | `results/phase9/E1_ESTIMATOR_CONFIRMATORY_RESULTS.json` |
| E2 | Is P4 THINK non-inferior to a fixed high-budget reference while using fewer simulations than the named adaptive baselines? | `scripts/run_phase9_e2_think.py` | `results/phase9/E2_THINK_CONFIRMATORY_RESULTS.json` |
| E3 | Does global shared-budget allocation beat equal split and how does the gap vary with N? | Original: `scripts/run_phase9_e3_allocator.py` (interrupted; original seeds retired). Amendment 2: `scripts/run_phase9_e3_amendment_2.py` (historical P5 precision-qualified sample counts) | `results/phase9/E3_ALLOCATOR_CONFIRMATORY_RESULTS_AMENDMENT_2.json` |
| E4 | Does PROBE improve on ACT/IDS/B8 and stay within epsilon of exact T1 DP? | `scripts/run_phase9_e4_probe.py` | `results/phase9/E4_PROBE_CONFIRMATORY_RESULTS.json` |
| E5 | Does pilot CRR predict quality-qualified compute savings on at least 100 held-out regimes? | `scripts/run_phase9_e5_predictive_index.py` | `results/phase9/E5_PREDICTIVE_INDEX_CONFIRMATORY_RESULTS.json` |
| E6 | How do forgetting and BOCPD affect regret, detection, and recovery after shifts? | `scripts/run_phase9_e6_shift.py` | `results/phase9/E6_SHIFT_CONFIRMATORY_RESULTS.json` |
| E7 | How sensitive are results to posterior sample count and the registered ablations? | `scripts/run_phase9_e7_ablations.py` | `results/phase9/E7_ABLATION_CONFIRMATORY_RESULTS.json` |

The original one-shot orchestrator is `scripts/run_phase9_all.py`; it completed E1/E2 and stopped during E3. E3 amendment 1 is separately pre-registered in `prereg/amendment_E3_v1.json`. The continuation runner completes E3 amendment 1 and E4–E7 without replaying E1/E2 or the retired original E3 streams. The usage ledger is `results/phase9/P9_TEST_SEED_USAGE.json`. It writes
`results/phase9/P9_TEST_SEED_USAGE.json` and `results/phase9/P9_RUN_INDEX.json`.
The seven raw experiment outputs remain separate; no omnibus pooled effect is
created across experiments with different experimental units.
